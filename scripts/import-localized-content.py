"""Import the prepared Russian content into this project's local CMS (the Russian edition keeps this language only)."""
from pathlib import Path
import datetime,importlib.util,json,subprocess
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def main():
    records=read(ROOT/'assets/localization/contents.json')
    backup=ROOT/'runtime/backups'/('before-localization-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
    backup.parent.mkdir(parents=True,exist_ok=True)
    with backup.open('wb') as stream:
        subprocess.run(api.COMPOSE+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction -uhuameilun huameilun cms_content'],stdout=stream,check=True)
    creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=api.login(creds['username'],creds['password'])
    cachefile=ROOT/'runtime/localization-import.json'
    cache=read(cachefile) if cachefile.exists() else {}
    try:
        for locale in ['ru']:
            count=0
            for kind in ['product','news','case']:
                existing=[];page=1
                while True:
                    data=api.request(f'/cms/contents?kind={kind}&locale={locale}&page={page}',token=token)['data']
                    existing+=data['rows']
                    if len(existing)>=data['total']:break
                    page+=1
                for row in [r for r in records if r['locale']==locale and r['kind']==kind]:
                    key=locale+'/'+kind+'/'+row['slug']
                    previous=next((r for r in existing if r['slug']==row['slug']),None)
                    if previous:
                        cache[key]=previous
                        continue # Never overwrite CMS edits on re-import.
                    result=api.request('/cms/contents','POST',row,token)
                    assert result['code']==200,(key,result.get('msg'))
                    public=api.request('/public/contents/'+kind+'/'+locale+'/'+row['slug'])['data']
                    saved=api.request('/cms/contents/'+str(public['id']),token=token)['data']
                    for field in ['title','summary','body','cover','publishedAt','status']:
                        assert saved[field]==row[field]==public[field],(key,field)
                    assert len(saved['gallery'])==len(row['gallery'])
                    cache[key]=saved;write(cachefile,cache);count+=1
            print(locale,'created',count,'records; saved/reopened/public verified',flush=True)
        write(cachefile,cache)
        print('Backup:',backup.relative_to(ROOT))
    finally:api.request('/logout','POST',token=token)
if __name__=='__main__':main()

