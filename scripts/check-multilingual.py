"""Focused checks for seven-language content, enquiries and public navigation."""
from pathlib import Path
import importlib.util,json,uuid,urllib.request,xml.etree.ElementTree as ET,sys
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
langs=['zh-CN','en','zh-TW','es','ko','ar','hi']
newlangs=langs[2:]
if '--browser-only' not in sys.argv:
    creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=api.login(creds['username'],creds['password'])
    created=[];inquiries=[];slug='locale-qa-'+uuid.uuid4().hex[:10]
    try:
        for lang in langs:
            for kind,count in [('product',17),('news',3),('case',3)]:
                data=api.request(f'/public/contents?kind={kind}&locale={lang}')['data']
                assert data['total']==count,(lang,kind,data['total'])
        for lang in newlangs:
            row=dict(kind='case',locale=lang,slug=slug,category=None,title='QA multilingual',summary='QA',body='Local multilingual verification.',cover='',gallery=[],status='draft',publishedAt='2026-01-01 10:00:00')
            assert api.request('/cms/contents','POST',row,token)['code']==200
            listed=api.request(f'/cms/contents?kind=case&locale={lang}&search=QA%20multilingual',token=token)['data']['rows']
            saved=next(r for r in listed if r['slug']==slug);created.append(saved['id'])
            assert api.request(f'/public/contents/case/{lang}/{slug}')['code']==404
            row['status']='published'
            assert api.request('/cms/contents/'+str(saved['id']),'PUT',row,token)['code']==200
            assert api.request(f'/public/contents/case/{lang}/{slug}')['data']['locale']==lang
            row['status']='draft';api.request('/cms/contents/'+str(saved['id']),'PUT',row,token)
            assert api.request(f'/public/contents/case/{lang}/{slug}')['code']==404
            requestid=str(uuid.uuid4());inquiries.append(requestid)
            inquiry=dict(requestId=requestid,locale=lang,name='QA multilingual',email='local-language-test@example.invalid',company='Local QA',product='Test',message='Local language verification only.',consent=True,website='')
            assert api.request('/public/inquiries','POST',inquiry)['code']==200,lang
            staff=api.request('/cms/inquiries',token=token)['data']['rows']
            assert any(r['locale']==lang and r['email']==inquiry['email'] for r in staff),lang
            print('PASS locale API, draft/publish/withdraw, inquiry saved:',lang,flush=True)
        assert api.request('/public/contents?kind=product&locale=fr')['code']==400
    finally:
        for cid in created:api.request('/cms/contents/'+str(cid),'DELETE',token=token)
        for requestid in inquiries:api.mysql("DELETE FROM cms_inquiry WHERE request_id='"+requestid+"' AND email='local-language-test@example.invalid';")
        api.request('/logout','POST',token=token)
xml=urllib.request.urlopen('http://127.0.0.1:3000/sitemap.xml',timeout=60).read()
tree=ET.fromstring(xml);locations=[e.text for e in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
assert len(locations)==210,len(locations)
for lang in langs:assert len([s for s in locations if '/'+lang+'/' in s or s.endswith('/'+lang)])==30
out=ROOT/'runtime/multilingual-review';out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='chrome')
    page=browser.new_page();errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    for width in [1440,390]:
        page.set_viewport_size({'width':width,'height':950})
        for lang in langs:
            paths=['','/products','/contact']
            if lang in newlangs:paths+=['/about','/news','/cases','/privacy','/products/metal-doors','/news/from-hardware-to-sheet-metal','/cases/corner-enclosure-profile-connections']
            for path in paths:
                url=f'http://127.0.0.1:3000/{lang}{path}'
                response=page.goto(url);page.wait_for_load_state('networkidle')
                assert response.status==200,(lang,path,response.status)
                assert page.locator('html').get_attribute('lang')==lang
                assert page.locator('html').get_attribute('dir')==('rtl' if lang=='ar' else 'ltr')
                assert page.locator('select.language-select option').count()==7
                assert page.locator('link[rel=canonical]').get_attribute('href')==url
                assert set(page.locator('link[hreflang]').evaluate_all('(els)=>els.map(e=>e.hreflang)'))==set(langs),(lang,path)
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(lang,path,width,'overflow')
                if path in ['/products/metal-doors','/cases/corner-enclosure-profile-connections']:
                    img=page.locator('.gallery-main img');img.scroll_into_view_if_needed();img.evaluate('(i)=>i.decode()')
                    old=img.get_attribute('src');page.locator('.gallery-thumbnails button').nth(1).click();img.evaluate('(i)=>i.decode()')
                    assert img.get_attribute('src')!=old
                if path=='' and lang in ['ar','hi','es']:
                    for image in page.locator('main img').all():
                        image.scroll_into_view_if_needed();image.evaluate('(i)=>i.decode()')
                    page.evaluate('scrollTo(0,0)');page.screenshot(path=str(out/f'{lang}-home-{width}.png'),full_page=True)
            print('PASS pages/SEO/layout/gallery:',lang,width,flush=True)
    # Switch a detail page without losing its slug, then back to a left-to-right locale.
    page.goto('http://127.0.0.1:3000/zh-CN/products/metal-doors');page.wait_for_load_state('networkidle')
    for lang in newlangs+['en']:
        page.locator('select.language-select').select_option(lang)
        page.wait_for_url('**/'+lang+'/products/metal-doors');page.wait_for_load_state('networkidle')
        expect(page.locator('html')).to_have_attribute('dir','rtl' if lang=='ar' else 'ltr')
        expect(page.locator('html')).to_have_attribute('lang',lang)
        expect(page.locator('link[rel=canonical]')).to_have_attribute('href','http://127.0.0.1:3000/'+lang+'/products/metal-doors')
    page.goto('http://127.0.0.1:3000/es/products?search=NoSuchProduct999');page.wait_for_load_state('networkidle')
    assert page.locator('.empty').count()==1
    assert not errors,errors
    browser.close()
print('PASS: 7 locales; 115 imported records; 210 sitemap URLs; desktop/mobile; switching; scoped content/inquiry checks')

