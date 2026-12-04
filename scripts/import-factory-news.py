
"""Publish three reviewed bilingual factory stories to the isolated local CMS."""
from pathlib import Path
import datetime,hashlib,importlib.util,json,subprocess,uuid
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets/factory-news'
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    articles=json.loads((ASSETS/'articles.json').read_text(encoding='utf-8'))
    manifest=json.loads((ASSETS/'manifest.json').read_text(encoding='utf-8'))
    approved={m['file']:m for m in manifest if m['publicUsage'] in ['team-history','storage-photo','ai-illustration']}
    assert next(m for m in manifest if m['file']=='factory-3.png')['publicUsage']=='excluded-reference-only'
    for image in approved.values():
        assert hashlib.sha256((ASSETS/image['file']).read_bytes()).hexdigest()==image['sha256']
    backup=ROOT/'runtime/backups'/('factory-news-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
    backup.parent.mkdir(parents=True,exist_ok=True)
    with backup.open('wb') as stream:
        subprocess.run(api.COMPOSE+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction -uhuameilun huameilun cms_content'],stdout=stream,check=True)
    creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=api.login(creds['username'],creds['password'])
    cachefile=ROOT/'runtime/factory-news-import.json'
    cache=json.loads(cachefile.read_text(encoding='utf-8')) if cachefile.exists() else {'uploads':{},'contents':{}}
    try:
        for image in approved.values():
            payload=(ASSETS/image['file']).read_bytes()
            if image['sha256'] not in cache['uploads']:
                boundary='hml-'+uuid.uuid4().hex
                body=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="factory-team.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+payload+f'\r\n--{boundary}--\r\n'.encode())
                result=api.request('/cms/media','POST',body,token,'multipart/form-data; boundary='+boundary)
                assert result['code']==200,result.get('msg')
                cache['uploads'][image['sha256']]=result['data']['url'];write(cachefile,cache)
        now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
        for locale in ['zh-CN','en']:
            existing=[];page=1
            while True:
                result=api.request('/cms/contents?kind=news&locale='+locale+'&page='+str(page),token=token)['data']
                existing+=result['rows']
                if len(existing)>=result['total']:break
                page+=1
            for item in reversed(articles):
                key=locale+'/'+item['slug']
                previous=next((r for r in existing if r['slug']==item['slug']),None)
                if previous:
                    assert cache['contents'].get(key)==previous,'Existing article changed; manage it in CMS: '+key
                    print(key,'already imported; retained',flush=True);continue
                copy=item['zh' if locale=='zh-CN' else 'en']
                image=approved[item.get('imageFile','factory-4.png')]
                url=cache['uploads'][image['sha256']]
                gallery=[dict(url=url,caption=item.get('captionZh','团队历史合影，拍摄时间未注明') if locale=='zh-CN' else item.get('captionEn','Archived team photograph; capture date unspecified'),source=item.get('sourceZh','华美伦企业资料') if locale=='zh-CN' else item.get('sourceEn','HUAMEILUN company materials'),sourcePage=None,reference=False)]
                article=dict(kind='news',locale=locale,slug=item['slug'],category=None,title=copy['title'],summary=copy['summary'],body=copy['body'],cover=url,gallery=gallery,status='published',publishedAt=now)
                response=api.request('/cms/contents','POST',article,token)
                assert response['code']==200,response.get('msg')
                public=api.request('/public/contents/news/'+key)['data']
                saved=api.request('/cms/contents/'+str(public['id']),token=token)['data']
                assert saved['title']==article['title'] and saved['body']==article['body']
                assert saved['cover']==url and saved['gallery'][0]['source']==gallery[0]['source']
                cache['contents'][key]=saved;write(cachefile,cache)
                print(key,'published and reopened',flush=True)
        print('3 articles / 6 language records; 3 approved images. Backup:',backup.relative_to(ROOT))
    finally:api.request('/logout','POST',token=token)
if __name__=='__main__':main()
