
"""Focused validation for client images, real CMS persistence and product galleries."""
from pathlib import Path
import importlib.util,json
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
cache=json.loads((ROOT/'runtime/client-product-import.json').read_text(encoding='utf-8'))
manifest=json.loads((ROOT/'assets/client-products/manifest.json').read_text(encoding='utf-8'))
out=ROOT/'runtime/client-products-review';out.mkdir(parents=True,exist_ok=True)
report=[]
def ok(text): report.append(text);print('PASS',text,flush=True)
cats=api.request('/public/categories')['data']
assert len(cats)==17
creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
token=api.login(creds['username'],creds['password'])
try:
    for key,expected in cache['contents'].items():
        locale,slug=key.split('/')
        row=api.request('/public/contents/product/'+key)['data']
        saved=api.request('/cms/contents/'+str(row['id']),token=token)['data']
        assert row['gallery']==saved['gallery']==expected['gallery']
        assert row['cover']==expected['cover']
        client=[i for i in row['gallery'] if not i['reference']]
        assert len(client)==sum(i['category']==slug for i in manifest)
        assert all(i['source']==('客户提供的产品图片' if locale=='zh-CN' else 'Product images supplied by the client') for i in client)
    ok('20 bilingual records reopened through CMS and public APIs; client sources and retained reference images match')
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,channel='chrome')
        context=browser.new_context(viewport={'width':1440,'height':1000},has_touch=True)
        page=context.new_page();errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        for locale in ['zh-CN','en']:
            for key,row in cache['contents'].items():
                if row['locale']!=locale:continue
                response=page.goto('http://127.0.0.1:3000/'+locale+'/products/'+row['slug'],wait_until='networkidle')
                assert response.status==200
                assert row['title'] in response.text()
                main=page.locator('.gallery-main')
                image=main.locator('img')
                image.evaluate('(img)=>img.decode()')
                assert image.get_attribute('src')==row['cover']
                count=len(row['gallery'])
                if count>1:
                    assert page.locator('.gallery-thumbnails button').count()==count
                    main.locator('.next').click()
                    expect(image).to_have_attribute('src',row['gallery'][1]['url'])
                    main.locator('.previous').click()
                    expect(image).to_have_attribute('src',row['gallery'][0]['url'])
                    main.locator('.previous').click()
                    expect(image).to_have_attribute('src',row['gallery'][-1]['url'])
                    main.focus();page.keyboard.press('ArrowRight')
                    expect(image).to_have_attribute('src',row['gallery'][0]['url'])
                    for i in range(count):
                        page.locator('.gallery-thumbnails button').nth(i).click()
                        expect(image).to_have_attribute('src',row['gallery'][i]['url'])
                        image.evaluate('(img)=>img.decode()')
                        expect(page.locator('figcaption .source')).to_contain_text(row['gallery'][i]['source'])
                else:
                    assert main.locator('button').count()==0
                    assert page.locator('.gallery-thumbnails').count()==0
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
            ok(locale+' detail routes: images, thumbnails, next/previous wrap, keyboard and per-image attribution')
            page.goto('http://127.0.0.1:3000/'+locale+'/products?category=metal-doors',wait_until='networkidle')
            card=page.locator('.content-card');assert card.count()==1
            first=card.locator('.card-media img').get_attribute('src')
            card.locator('.card-gallery-controls button').last.click()
            assert card.locator('.card-media img').get_attribute('src')!=first
            assert '?category=metal-doors' in page.url
            card.locator('.card-gallery-controls button').first.click()
            expect(card.locator('.card-media img')).to_have_attribute('src',first)
            card.locator('.card-body').click()
            page.wait_for_url('**/'+locale+'/products/metal-doors')
            page.reload(wait_until='networkidle')
            expect(page.locator('.gallery-count')).to_have_text('1 / 5')
            page.locator('.detail-grid').screenshot(path=str(out/(locale+'-detail-desktop.png')),style='header{visibility:hidden!important}')
            page.set_viewport_size({'width':390,'height':844})
            page.reload(wait_until='networkidle')
            main=page.locator('.gallery-main');first=main.locator('img').get_attribute('src')
            main.scroll_into_view_if_needed()
            box=main.bounding_box();cdp=context.new_cdp_session(page)
            y=box['y']+box['height']*.5
            right=box['x']+box['width']*.8;left=box['x']+box['width']*.2
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':right,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':left,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            expect(page.locator('.gallery-count')).to_have_text('2 / 5')
            assert main.locator('img').get_attribute('src')!=first
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':left,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':right,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
            cdp.detach()
            expect(page.locator('.gallery-count')).to_have_text('1 / 5')
            assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
            page.screenshot(path=str(out/(locale+'-detail-mobile.png')),full_page=True)
            page.goto('http://127.0.0.1:3000/'+locale+'/products',wait_until='networkidle')
            assert page.locator('.content-card').count()==12
            page.locator('.pagination button').last.click()
            page.wait_for_url('**page=2');expect(page.locator('.content-card')).to_have_count(5)
            assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
            page.goto('http://127.0.0.1:3000/'+locale+'/products?category=lighting-profiles',wait_until='networkidle')
            assert page.locator('.content-card').count()==1
            assert page.locator('.card-gallery-controls').count()==0
            page.goto('http://127.0.0.1:3000/'+locale+'/products?category=wardrobes',wait_until='networkidle')
            assert page.locator('.content-card').count()==1
            assert page.locator('.card-gallery-controls').count()==0
            page.set_viewport_size({'width':1440,'height':1000})
            page.goto('http://127.0.0.1:3000/'+locale+'/products',wait_until='networkidle')
            page.screenshot(path=str(out/(locale+'-listing-desktop.png')),full_page=True)
            ok(locale+' list filtering/pagination, card switching without navigation, detail link, mobile swipe, single/no-image states')
        context.add_cookies([{'name':'Admin-Token','value':token,'url':'http://127.0.0.1:5173/'}])
        page.goto('http://127.0.0.1:5173/admin/cms/products',wait_until='networkidle')
        expect(page.get_by_role('heading',name='产品管理')).to_be_visible(timeout=20000)
        page.get_by_placeholder('标题或摘要').fill('金属门与门框')
        page.get_by_role('button',name='查询',exact=True).click()
        row=page.get_by_role('row').filter(has=page.get_by_role('cell',name='金属门与门框',exact=True))
        row.get_by_role('button',name='编辑',exact=True).click()
        dialog=page.get_by_role('dialog')
        expect(dialog.locator('.gallery-item')).to_have_count(5)
        expect(dialog.locator('.gallery-item').first.get_by_placeholder('来源：手册或摄影者名称')).to_have_value('客户提供的产品图片')
        page.screenshot(path=str(out/'admin-gallery.png'))
        dialog.get_by_role('button',name='取消',exact=True).click()
        ok('Real admin editor displays new category, five saved images and image source')
        assert not errors,errors
        browser.close()
    (out/'results.json').write_text(json.dumps({'passed':report,'jsErrors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
finally: api.request('/logout','POST',token=token)
