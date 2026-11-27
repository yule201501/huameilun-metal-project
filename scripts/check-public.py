from pathlib import Path
import json, urllib.request, urllib.error, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
base='http://127.0.0.1:3000'
checks=[]
def check(name,value):
    assert value,name
    checks.append(name);print('PASS',name)
for locale,title in [('zh-CN','户外橱柜'),('en','Outdoor kitchens')]:
    path=f'/{locale}/products/outdoor-kitchens'
    html=urllib.request.urlopen(base+path).read().decode()
    check(locale+' product content in initial HTML',title in html and '<h1' in html)
    check(locale+' canonical and hreflang',f'href="{base+path}"' in html and 'rel="canonical"' in html and 'hreflang="zh-CN"' in html and 'hreflang="en"' in html)
    check(locale+' noindex before production', 'noindex, nofollow' in html)
xml=ET.fromstring(urllib.request.urlopen(base+'/sitemap.xml').read())
urls=[e.text for e in xml.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
check('sitemap includes only supported locales and published records',len(urls)==34 and all(u.startswith(base+'/zh-CN') or u.startswith(base+'/en') for u in urls) and not any('qa-' in u or 'persist-' in u for u in urls))
check('local robots blocks indexing','Disallow: /' in urllib.request.urlopen(base+'/robots.txt').read().decode())
for path in ['/fr/products','/en/products/missing-record']:
    try: status=urllib.request.urlopen(base+path).status
    except urllib.error.HTTPError as e: status=e.code
    check('real 404 '+path,status==404)
(ROOT/'runtime/public-checks.json').write_text(json.dumps({'passed':len(checks),'checks':checks},indent=2),encoding='utf-8')
