"""Focused checks for the Russian edition: Russian content and enquiries only, public URLs without a language prefix."""
from pathlib import Path
import importlib.util,json,re,sys,urllib.request,uuid,xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
SITE='http://127.0.0.1:3000'
FORM_EMAIL='local-russian-form@example.invalid'
CJK=re.compile('[\u3400-\u9fff]')
CYRILLIC=re.compile('[\u0400-\u04ff]')
PAGES=['','/about','/contact','/privacy','/products','/news','/cases','/products/metal-doors','/products/shelving',
       '/news/from-hardware-to-sheet-metal','/cases/corner-enclosure-profile-connections']
dictionary=json.loads((ROOT/'frontend/site/app/locales/messages.json').read_text(encoding='utf-8'))['ru']

creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
token=api.login(creds['username'],creds['password'])
created=[];slug='locale-qa-'+uuid.uuid4().hex[:10]
try:
    if '--browser-only' not in sys.argv:
        for kind,count in [('product',17),('news',3),('case',3)]:
            first=api.request(f'/public/contents?kind={kind}&locale=ru')['data']
            rows=first['rows']+api.request(f'/public/contents?kind={kind}&locale=ru&page=2')['data']['rows']  # 12 per page
            assert first['total']==count==len(rows),(kind,first['total'],len(rows))
            for row in rows:
                assert CYRILLIC.search(row['title']) and not CJK.search(row['title']+row['summary']+row['body']),row['slug']
                assert all(CYRILLIC.search(image['caption']) for image in row['gallery']),row['slug']
        categories=api.request('/public/categories')['data']
        # Category names reach the page through the fixed dictionary, keyed by their English name.
        assert len(categories)==17 and all(c['nameEn'] in dictionary for c in categories),[c['nameEn'] for c in categories if c['nameEn'] not in dictionary]
        for locale in ['en','zh-CN','zh-TW','es','ko','ar','hi','fr']:
            assert api.request(f'/public/contents?kind=product&locale={locale}')['code']==400,locale
        row=dict(kind='case',locale='ru',slug=slug,category=None,title='QA russian',summary='QA',body='Local verification of the Russian edition.',cover='',gallery=[],status='draft',publishedAt='2026-01-01 10:00:00')
        assert api.request('/cms/contents','POST',row,token)['code']==200
        listed=api.request('/cms/contents?kind=case&locale=ru&search=QA%20russian',token=token)['data']['rows']
        saved=next(r for r in listed if r['slug']==slug);created.append(saved['id'])
        assert api.request('/public/contents/case/ru/'+slug)['code']==404
        row['status']='published'
        assert api.request('/cms/contents/'+str(saved['id']),'PUT',row,token)['code']==200
        detail=api.request('/public/contents/case/ru/'+slug)['data']
        assert detail['locale']=='ru' and [item['locale'] for item in detail['translations']]==['ru']
        row['locale']='en'
        assert api.request('/cms/contents/'+str(saved['id']),'PUT',row,token)['code']!=200
        row['locale']='ru';row['status']='draft'
        api.request('/cms/contents/'+str(saved['id']),'PUT',row,token)
        assert api.request('/public/contents/case/ru/'+slug)['code']==404
        for locale in ['ru','en']:
            inquiry=dict(requestId=str(uuid.uuid4()),locale=locale,name='Проверка сайта',email='local-russian-test@example.invalid',company='Local QA',product='Test',
                         message='Проверка сохранения запроса на локальном сайте.',consent=True,website='')
            result=api.request('/public/inquiries','POST',inquiry)
            assert (result['code']==200)==(locale=='ru'),(locale,result)
        staff=api.request('/cms/inquiries',token=token)['data']['rows']
        lead=next((r for r in staff if r['email']=='local-russian-test@example.invalid'),None)
        assert lead and lead['locale']=='ru' and lead['name']=='Проверка сайта' and lead['message']=='Проверка сохранения запроса на локальном сайте.',lead
        print('PASS API: 23 Russian records, category names covered, other locales rejected, draft/publish/withdraw, Russian enquiry saved and readable',flush=True)
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    tree=ET.fromstring(opener.open(SITE+'/sitemap.xml',timeout=60).read())
    locations=[e.text for e in tree.iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]
    assert len(locations)==30 and len(set(locations))==30,len(locations)
    assert all(url.startswith(SITE+'/') for url in locations),locations[:3]
    assert not any(re.search(r'/(ru|en|zh-CN|zh-TW|es|ko|ar|hi)(/|$)',url) for url in locations),locations[:5]
    assert locations[0]==SITE+'/' and SITE+'/products/metal-doors' in locations
    print('PASS sitemap: 30 unprefixed URLs',flush=True)
    out=ROOT/'runtime/russian-review';out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,channel='chrome',args=['--no-proxy-server'])
        page=browser.new_page();errors=[];console=[]
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('console',lambda message:console.append(message.type+': '+message.text) if message.type in ('warning','error') else None)
        def settle():
            # The map frame on the contact page keeps loading; the page itself is ready before that.
            try: page.wait_for_load_state('networkidle',timeout=15000)
            except Exception: pass
        def load(path):
            response=page.goto(SITE+path,wait_until='domcontentloaded');settle()
            assert response.status==200,(path,response.status)
            html=page.locator('html')
            assert html.get_attribute('lang')=='ru' and html.get_attribute('dir')=='ltr',path
            assert page.locator('select.language-select').count()==0,path
            assert page.locator('link[rel=canonical]').get_attribute('href')==SITE+(path or '/'),(path,page.locator('link[rel=canonical]').get_attribute('href'))
            assert page.locator('link[hreflang]').count()==0,path
            assert page.locator('a[href*="/en"],a[href*="/zh-CN"],a[href^="/ru"]').count()==0,path
            body=page.locator('body').inner_text()
            assert not CJK.search(body),(path,'Chinese text on the page')
            assert CYRILLIC.search(page.locator('main').inner_text()),(path,'no Russian text')
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(path,'horizontal overflow')
        for width in [1440,390]:
            page.set_viewport_size({'width':width,'height':950})
            for path in PAGES:
                load(path)
                if path=='/products/metal-doors':
                    img=page.locator('.gallery-main img');img.scroll_into_view_if_needed();img.evaluate('(i)=>i.decode()')
                    old=img.get_attribute('src');page.locator('.gallery-thumbnails button').nth(1).click();img.evaluate('(i)=>i.decode()')
                    assert img.get_attribute('src')!=old
                print('PASS page:',width,path,flush=True)
            # The enquiry button sits in the header on every width. On a phone the header has two rows:
            # logo and menu button on top, the enquiry button below, flush right like the menu button.
            enquire=page.locator('.header-actions .button').bounding_box()
            assert enquire and enquire['x']>=0 and enquire['x']+enquire['width']<=width+1,(width,enquire)
            if width==390:
                brand=page.locator('.brand').bounding_box();toggle=page.locator('.mobile-toggle').bounding_box()
                assert brand and toggle and brand['x']+brand['width']<=toggle['x']+1,(width,brand,toggle)
                assert enquire['y']>=toggle['y']+toggle['height']-1,(width,toggle,enquire)
                assert abs(enquire['x']+enquire['width']-(toggle['x']+toggle['width']))<=1,(width,toggle,enquire)
            # Screenshots for visual review; lazy images are loaded first.
            for name,path in [('home',''),('about','/about'),('contact','/contact'),('products','/products'),('product','/products/metal-doors'),('news','/news'),('case','/cases/corner-enclosure-profile-connections')]:
                page.goto(SITE+path,wait_until='domcontentloaded');settle()
                page.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
                for image in page.locator('main img').all():
                    try: image.scroll_into_view_if_needed(timeout=3000);image.evaluate('(i)=>i.decode().catch(()=>{})')
                    except Exception: pass
                page.evaluate('scrollTo(0,0)');page.wait_for_timeout(400)
                page.screenshot(path=str(out/f'{name}-{width}.png'),full_page=True)
            print('PASS header and screenshots:',width,flush=True)
        page.goto(SITE+'/products?search=NoSuchProduct999',wait_until='domcontentloaded');settle()
        assert page.locator('.empty').count()==1 and 'Пока нет материалов' in page.locator('.empty').inner_text()
        for path in ['/ru/products','/en','/zh-CN','/products/no-such-product','/no-such-page']:
            response=page.goto(SITE+path,wait_until='domcontentloaded')
            assert response.status==404,(path,response.status)
            assert 'не найден' in page.locator('body').inner_text().lower(),path
        # The error page offers one way back: a button that returns to the Russian home page.
        # Settle first: like any server-rendered page, the button works once the page script has loaded.
        settle()
        assert page.locator('main button',has_text='На главную').count()==1
        page.locator('main button').click();page.wait_for_url(SITE+'/',timeout=60000);settle()
        assert CYRILLIC.search(page.locator('main h1').first.inner_text())
        # The public form: fill, consent and submit; the staff view is checked afterwards.
        page.set_viewport_size({'width':1440,'height':950})
        page.goto(SITE+'/contact',wait_until='domcontentloaded');settle();page.locator('form.inquiry-form').wait_for()
        page.fill('input[autocomplete=name]','Иван Петров');page.fill('input[type=email]',FORM_EMAIL);page.fill('input[autocomplete=organization]','ООО Пример')
        page.fill('textarea','Нужны душевые ограждения по нашим размерам, около 50 штук.')
        page.check('input[type=checkbox]');page.click('button[type=submit]')
        page.locator('.success-box').wait_for(timeout=20000)
        assert 'Номер обращения' in page.locator('.success-box').inner_text() and page.locator('.success-box code').inner_text()
        staff=api.request('/cms/inquiries',token=token)['data']['rows']
        lead=next(r for r in staff if r['email']==FORM_EMAIL)
        assert lead['locale']=='ru' and lead['name']=='Иван Петров' and lead['company']=='ООО Пример' and lead['message'].startswith('Нужны душевые ограждения'),lead
        print('PASS form submission, search empty state, old language addresses and missing pages return the Russian error page',flush=True)
        (out/'console.txt').write_text('\n'.join(console),encoding='utf-8')
        assert not errors,errors
        assert not [line for line in console if 'Vue warn' in line or 'Hydration' in line],console[:10]
        browser.close()
finally:
    for cid in created: api.request('/cms/contents/'+str(cid),'DELETE',token=token)
    api.mysql("DELETE FROM cms_inquiry WHERE email IN ('local-russian-test@example.invalid','"+FORM_EMAIL+"');")
    api.request('/logout','POST',token=token)
print('PASS: Russian edition; 23 records; 30 sitemap URLs; desktop 1440 and phone 390; enquiry form; old language addresses retired')
