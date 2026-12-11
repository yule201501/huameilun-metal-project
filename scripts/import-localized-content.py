"""Import the prepared Russian content into this project's local CMS (the Russian edition keeps this language only)."""
from pathlib import Path
import csv,datetime,importlib.util,json,re,subprocess
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def seed_products():
    """Use exact initialization values, not an empty cover, to identify seed products."""
    sql=(ROOT/'deploy/sql/02_cms.sql').read_text(encoding='utf-8')
    seeds={}
    for columns,values in re.findall(r'INSERT INTO cms_content\(([^)]+)\) VALUES \(([^\n]+)\);',sql):
        row=dict(zip(columns.split(','),next(csv.reader([values],quotechar="'",doublequote=True)),strict=True))
        if row['kind']=='product' and row['locale']=='ru':
            seeds[row['slug']]={**row,'cover':'','gallery':[]}
    if not seeds: raise ValueError('Russian initialization products were not found; import stopped.')
    return seeds

def sql_text(value):
    # UTF-8 hex literals avoid shell quoting and connection-encoding ambiguities.
    return "CONVERT(X'"+value.encode('utf-8').hex()+"' USING utf8mb4)"

def upgrade_seed(previous,row,seed):
    """Atomically upgrade unchanged seeds, preserving IDs and concurrent CMS edits."""
    if not seed or any(previous.get(field)!=value for field,value in seed.items()):
        return False
    fields={'title':'title','summary':'summary','body':'body','cover':'cover',
            'status':'status','published_at':'publishedAt'}
    assignments=[column+'='+sql_text(row[field]) for column,field in fields.items()]
    assignments.append('gallery_json='+sql_text(json.dumps(row['gallery'],ensure_ascii=False)))
    conditions=['id='+str(int(previous['id']))]
    conditions += ['BINARY '+field+'=BINARY '+sql_text(value) for field,value in seed.items() if field!='gallery']
    conditions += ["(gallery_json IS NULL OR CAST(gallery_json AS CHAR)='[]')",
                   'updated_at=created_at','published_at=created_at']
    result=api.mysql('UPDATE cms_content SET '+','.join(assignments)+' WHERE '+
                     ' AND '.join(conditions)+'; SELECT ROW_COUNT();')
    return result.strip()=='1'

def main():
    records=read(ROOT/'assets/localization/contents.json')
    seeds=seed_products()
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
            count=0;upgraded=0;preserved=0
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
                        if not upgrade_seed(previous,row,seeds.get(row['slug'])):
                            cache[key]=previous;preserved+=1
                            continue # Preserve completed imports and CMS edits on re-import.
                        upgraded+=1
                    else:
                        result=api.request('/cms/contents','POST',row,token)
                        assert result['code']==200,(key,result.get('msg'))
                        count+=1
                    public=api.request('/public/contents/'+kind+'/'+locale+'/'+row['slug'])['data']
                    saved=api.request('/cms/contents/'+str(public['id']),token=token)['data']
                    for field in ['title','summary','body','cover','publishedAt','status']:
                        assert saved[field]==row[field]==public[field],(key,field)
                    assert saved['gallery']==row['gallery']==public['gallery'],key
                    cache[key]=saved;write(cachefile,cache)
            print(locale,'created',count,'upgraded seeds',upgraded,'preserved',preserved,
                  'records; saved/reopened/public verified',flush=True)
        write(cachefile,cache)
        print('Backup:',backup.relative_to(ROOT))
    finally:api.request('/logout','POST',token=token)
if __name__=='__main__':main()

