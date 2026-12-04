"""Import reviewed catalog images into the isolated local CMS through its real upload/save API.

python scripts/import-product-references.py --migrate-only  # once, before new backend starts
python scripts/import-product-references.py                 # while local backend is running
Only standard-library Python is required. No original PDF or imaging dependency is needed.
"""
from pathlib import Path
import argparse, datetime, importlib.util, json, subprocess, uuid, hashlib

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('local_cms', ROOT/'scripts/check-api.py')
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def migrate():
    if '002-product-gallery' in api.mysql('SELECT version FROM cms_schema_version;'):
        print('Gallery migration already applied.'); return
    backup = ROOT/'runtime/backups'/('before-gallery-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
    backup.parent.mkdir(parents=True, exist_ok=True)
    with backup.open('wb') as output:
        subprocess.run(api.COMPOSE+['exec','-T','mysql','sh','-c',
            'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction -uhuameilun huameilun cms_content cms_schema_version'], stdout=output, check=True)
    api.mysql((ROOT/'deploy/sql/04_product_gallery.sql').read_text(encoding='utf-8'))
    print('Gallery migration applied; backup:', backup.relative_to(ROOT))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--migrate-only', action='store_true')
    parser.add_argument('--categories', nargs='+', help='Import only these product categories; leave other records unchanged')
    args = parser.parse_args()
    if args.migrate_only: migrate(); return
    assert '002-product-gallery' in api.mysql('SELECT version FROM cms_schema_version;'), 'Apply --migrate-only and restart the updated backend first.'
    folder = ROOT/'assets/product-references'
    manifest = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    if args.categories:
        assert set(args.categories) <= {m['category'] for m in manifest}, 'Unknown product category'
        manifest = [m for m in manifest if m['category'] in args.categories]
    for item in manifest:
        assert hashlib.sha256((folder/item['file']).read_bytes()).hexdigest() == item['sha256'], 'Asset differs from reviewed manifest: '+item['file']
    credentials = dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token = api.login(credentials['username'], credentials['password'])
    cache_path = ROOT/'runtime/product-reference-import.json'
    cache = json.loads(cache_path.read_text(encoding='utf-8')) if cache_path.exists() else {'uploads':{}, 'contents':{}}
    targets = []
    for locale in ['zh-CN','en']:
        rows = api.request('/cms/contents?kind=product&locale='+locale, token=token)['data']['rows']
        for category in dict.fromkeys(m['category'] for m in manifest):
            row = next((r for r in rows if r['slug']==category and r['category']==category), None)
            assert row is not None, 'Missing target product: '+locale+'/'+category
            previous = cache['contents'].get(str(row['id']))
            if row.get('cover') or row.get('gallery'):
                assert previous and row['cover']==previous['cover'] and row['gallery']==previous['gallery'], 'Existing media was edited; refusing to overwrite: '+locale+'/'+category
            targets.append(row)
    backup = ROOT/'runtime/backups'/('product-media-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.json')
    write_json(backup, targets)
    for item in manifest:
        key = item['sha256']
        if key not in cache['uploads']:
            boundary = 'hml-'+uuid.uuid4().hex
            body = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="reference.png"\r\nContent-Type: image/png\r\n\r\n'.encode()
                +(folder/item['file']).read_bytes()+f'\r\n--{boundary}--\r\n'.encode())
            result = api.request('/cms/media','POST',body,token,'multipart/form-data; boundary='+boundary)
            assert result['code']==200, result.get('msg')
            cache['uploads'][key] = result['data']['url']
            write_json(cache_path, cache)
    for row in targets:
        gallery = [{'url':cache['uploads'][m['sha256']], 'caption':m['captionZh' if row['locale']=='zh-CN' else 'captionEn'],
                    'source':m['source'], 'sourcePage':m['sourcePage'], 'reference':True}
                   for m in manifest if m['category']==row['category']]
        current = api.request('/cms/contents/'+str(row['id']), token=token)['data']
        assert current==row, 'Content changed during import; retry after review.'
        row.update(cover=gallery[0]['url'], gallery=gallery)
        result = api.request('/cms/contents/'+str(row['id']),'PUT',row,token)
        assert result['code']==200, result.get('msg')
        reopened = api.request('/cms/contents/'+str(row['id']),token=token)['data']
        cache['contents'][str(row['id'])] = {'cover':reopened['cover'],'gallery':reopened['gallery']}
        write_json(cache_path, cache)
        print(row['locale'],row['slug'],len(reopened['gallery']),'images saved and reopened')
    print('Imported',len({m['sha256'] for m in manifest}),'unique images;',len(manifest),'category image placements into',len(targets),'language records. Backup:',backup.relative_to(ROOT))
    api.request('/logout','POST',token=token)

if __name__=='__main__': main()
