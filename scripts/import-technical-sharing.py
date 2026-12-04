"""Import reviewed processing-sample articles into the local technical-insights CMS."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,subprocess,uuid
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/technical-sharing'
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    articles=read(ASSETS/'articles.json')
    manifest={m['file']:m for m in read(ASSETS/'manifest.json')}
    for file,image in manifest.items():
        assert hashlib.sha256((ASSETS/file).read_bytes()).hexdigest()==image['sha256']
    backup=ROOT/'runtime/backups'/('technical-sharing-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
    backup.parent.mkdir(parents=True,exist_ok=True)
    with backup.open('wb') as stream:
        subprocess.run(api.COMPOSE+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction -uhuameilun huameilun cms_content'],stdout=stream,check=True)
    credentials=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=api.login(credentials['username'],credentials['password'])
    cachefile=ROOT/'runtime/technical-sharing-import.json'
    cache=read(cachefile) if cachefile.exists() else {'uploads':{},'contents':{}}
    try:
        for file,image in manifest.items():
            sha=image['sha256']
            if sha in cache['uploads']:continue
            boundary='hml-'+uuid.uuid4().hex
            mime='image/png' if file.endswith('.png') else 'image/jpeg'
            body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{file}"\r\nContent-Type: {mime}\r\n\r\n'.encode()+(ASSETS/file).read_bytes()+f'\r\n--{boundary}--\r\n'.encode())
            result=api.request('/cms/media','POST',body,token,'multipart/form-data; boundary='+boundary)
            assert result['code']==200,result.get('msg')
            cache['uploads'][sha]=result['data']['url'];write(cachefile,cache)
        now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
        for locale in ['zh-CN','en']:
            existing=[];page=1
            while True:
                result=api.request('/cms/contents?kind=case&locale='+locale+'&page='+str(page),token=token)['data']
                existing+=result['rows']
                if len(existing)>=result['total']:break
                page+=1
            for item in reversed(articles):
                key=locale+'/'+item['slug']
                previous=next((r for r in existing if r['slug']==item['slug']),None)
                if previous:
                    assert cache['contents'].get(key)==previous,'Existing content changed; use CMS: '+key
                    print('Retained',key);continue
                lang='zh' if locale=='zh-CN' else 'en'
                gallery=[]
                for image in item['images']:
                    gallery.append(dict(url=cache['uploads'][manifest[image['file']]['sha256']],caption=image[lang],source='客户提供《钣金网站》· 加工案例展示' if lang=='zh' else 'Client-supplied company document: processing samples',sourcePage=None,reference=False))
                article=dict(kind='case',locale=locale,slug=item['slug'],category=None,**item[lang],cover=gallery[0]['url'],gallery=gallery,status='published',publishedAt=now)
                response=api.request('/cms/contents','POST',article,token)
                assert response['code']==200,response.get('msg')
                public=api.request('/public/contents/case/'+key)['data']
                saved=api.request('/cms/contents/'+str(public['id']),token=token)['data']
                for field in ['kind','title','summary','body','cover','status','publishedAt']:
                    assert saved[field]==article[field],field
                assert len(saved['gallery'])==2
                assert [g['url'] for g in saved['gallery']]==[g['url'] for g in gallery]
                assert saved['gallery'][0]['source']==gallery[0]['source']
                assert public['body']==article['body']
                cache['contents'][key]=saved;write(cachefile,cache)
                print('PASS published/reopened/public',key)
        print('3 articles, 6 bilingual records, 6 original images. Backup:',backup.relative_to(ROOT))
    finally:api.request('/logout','POST',token=token)
if __name__=='__main__':main()

