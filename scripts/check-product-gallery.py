"""Focused integration/browser checks for the local catalog import and CMS gallery."""
from pathlib import Path
import importlib.util, json, uuid, copy, urllib.request, sys
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
SITE='http://127.0.0.1:3000';ADMIN='http://127.0.0.1:5173/admin'
checks=[]
def ok(label): checks.append(label); print('PASS',label,flush=True)
credentials=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
token=api.login(credentials['username'],credentials['password'])
targets={'outdoor-kitchens':5,'display-stands':5,'signage':6,'recycling-bins':3,'commercial-cabinets':2,'wine-cabinets':2}
for locale in ['zh-CN','en']:
    for category, count in targets.items():
        row=api.request('/public/contents/product/'+locale+'/'+category)['data']
        references=[i for i in row['gallery'] if i['reference']]
        assert len(references)==count
        assert row['cover']==row['gallery'][0]['url']
        assert all(i['source'] and i['sourcePage'] for i in references)
ok('Original 23 reference placements and source attribution preserved alongside client images')
sample=api.request('/public/contents/product/zh-CN/outdoor-kitchens')['data']
slug='gallery-qa-'+uuid.uuid4().hex
temporary=dict(kind='product',locale='zh-CN',slug=slug,category='outdoor-kitchens',title=slug,summary='Local gallery test',body='QA only',cover=sample['cover'],gallery=sample['gallery'][:2],status='draft',publishedAt='2026-01-01 10:00:00')
cid=None
try:
    invalid=copy.deepcopy(temporary);invalid['gallery'][0]['source']=''
    assert api.request('/cms/contents','POST',invalid,token)['code']!=200
    invalid=copy.deepcopy(temporary);invalid['gallery'][0]['sourcePage']=None
    assert api.request('/cms/contents','POST',invalid,token)['code']!=200
    invalid=copy.deepcopy(temporary);invalid['gallery'][0]['url']='https://example.invalid/image.png'
    assert api.request('/cms/contents','POST',invalid,token)['code']!=200
    invalid=copy.deepcopy(temporary);invalid['gallery']=[temporary['gallery'][0]]*13
    assert api.request('/cms/contents','POST',invalid,token)['code']!=200
    invalid=copy.deepcopy(temporary);invalid['gallery']=[temporary['gallery'][0]]*2
    assert api.request('/cms/contents','POST',invalid,token)['code']!=200
    ok('server rejects missing reference attribution, external URLs, oversize and duplicate galleries')
    assert api.request('/cms/contents','POST',temporary,token)['code']==200
    cid=next(r['id'] for r in api.request('/cms/contents?kind=product&locale=zh-CN&search='+slug,token=token)['data']['rows'] if r['slug']==slug)
    assert api.request('/public/contents/product/zh-CN/'+slug)['code']==404
    ok('gallery draft remains private')
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,channel='chrome')
        context=browser.new_context(viewport={'width':1440,'height':1000})
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        for locale in ([] if '--admin-only' in sys.argv else ['zh-CN','en']):
            for category in targets:
                current=api.request('/public/contents/product/'+locale+'/'+category)['data']
                count=len(current['gallery'])
                response=page.goto(f'{SITE}/{locale}/products/{category}',wait_until='networkidle')
                assert response.status==200
                with urllib.request.urlopen(f'{SITE}/{locale}/products/{category}') as html:
                    assert current['gallery'][0]['source'] in html.read().decode('utf-8')
                expect(page.locator('.gallery-thumbnails button')).to_have_count(count)
                for index in range(count):
                    page.locator('.gallery-thumbnails button').nth(index).click()
                    image=page.locator('.gallery-main img')
                    expect(image).to_be_visible()
                    page.wait_for_function("document.querySelector('.gallery-main img')?.naturalWidth > 0")
                    expect(page.locator('figcaption .image-attribution .source')).to_contain_text(current['gallery'][index]['source'])
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
            page.goto(f'{SITE}/{locale}/products',wait_until='networkidle')
            visible=api.request('/public/contents?kind=product&locale='+locale)['data']['rows']
            expected=sum(any(i['url']==row['cover'] and i['reference'] for i in row['gallery']) for row in visible)
            expect(page.locator('.content-card .reference-label')).to_have_count(expected)
            if locale=='zh-CN': page.screenshot(path=str(ROOT/'runtime/product-references-desktop.png'),full_page=True)
        if '--admin-only' not in sys.argv: ok('Chinese/English SSR, reference gallery switches and visible cover attribution')
        page.set_viewport_size({'width':390,'height':844})
        for locale in ([] if '--admin-only' in sys.argv else ['zh-CN','en']):
            for path in ['products','products/outdoor-kitchens','products/recycling-bins']:
                page.goto(f'{SITE}/{locale}/{path}',wait_until='networkidle')
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
        if '--admin-only' not in sys.argv:
            page.goto(SITE+'/zh-CN/products/outdoor-kitchens',wait_until='networkidle')
            page.screenshot(path=str(ROOT/'runtime/product-references-mobile.png'),full_page=True)
            ok('390px mobile listing and reference details fit both languages')
        page.set_viewport_size({'width':1440,'height':1000})
        context.add_cookies([{'name':'Admin-Token','value':token,'url':'http://127.0.0.1:5173/'}])
        page.goto(ADMIN+'/cms/products',wait_until='networkidle')
        expect(page.get_by_role('heading',name='产品管理')).to_be_visible(timeout=20000)
        page.get_by_placeholder('标题或摘要').fill(slug)
        page.get_by_role('button',name='查询',exact=True).click()
        row=page.get_by_role('row').filter(has=page.get_by_role('cell',name=slug,exact=True))
        row.get_by_role('button',name='编辑',exact=True).click()
        dialog=page.get_by_role('dialog');items=dialog.locator('.gallery-item')
        expect(items).to_have_count(2)
        expect(items.first.get_by_placeholder('来源：手册或摄影者名称')).to_have_value(temporary['gallery'][0]['source'])
        items.nth(1).get_by_role('button',name='上移',exact=True).click()
        items.first.get_by_role('button',name='设为封面',exact=True).click()
        with page.expect_response(lambda r:'/api/cms/contents/' in r.url and r.request.method=='PUT') as saved:
            dialog.get_by_role('button',name='保存',exact=True).click()
        assert saved.value.json()['code']==200
        expect(dialog).not_to_be_visible()
        row.get_by_role('button',name='编辑',exact=True).click()
        expect(items.first.get_by_placeholder('图片说明（必填，使用当前内容语言）')).to_have_value(temporary['gallery'][1]['caption'])
        expect(items.first.get_by_role('button',name='当前封面',exact=True)).to_be_disabled()
        ok('admin source refill, order change, set cover, save and reopen persist')
        replacement=ROOT/'assets/product-references/signage/01-catalog-4-p049-0.png'
        with page.expect_file_chooser() as chooser:
            items.first.get_by_role('button',name='替换图片',exact=True).click()
        with page.expect_response(lambda r:'/api/cms/media' in r.url and r.request.method=='POST') as uploaded:
            chooser.value.set_files(str(replacement))
        result=uploaded.value.json();assert result['code']==200
        expect(items.first.get_by_placeholder('来源：手册或摄影者名称')).to_have_value('')
        expect(items.first.get_by_placeholder('图片说明（必填，使用当前内容语言）')).to_have_value('')
        expect(items.first.get_by_role('checkbox')).not_to_be_checked()
        items.first.get_by_placeholder('图片说明（必填，使用当前内容语言）').fill('QA replacement reference')
        items.first.locator('.el-checkbox').click()
        items.first.get_by_placeholder('来源：手册或摄影者名称').fill('前沿-环艺产品手册.pdf')
        items.first.get_by_role('spinbutton').fill('49')
        publish=dialog.locator('.el-form-item').filter(has=page.locator('label',has_text='发布状态'))
        publish.locator('.el-select').click();page.get_by_role('option',name='已发布',exact=True).click()
        with page.expect_response(lambda r:'/api/cms/contents/' in r.url and r.request.method=='PUT') as saved:
            dialog.get_by_role('button',name='保存',exact=True).click()
        assert saved.value.json()['code']==200
        expect(dialog).not_to_be_visible()
        reopened=api.request('/cms/contents/'+str(cid),token=token)['data']
        assert reopened['cover']==result['data']['url']==reopened['gallery'][0]['url']
        page.goto(SITE+'/zh-CN/products/'+slug,wait_until='networkidle')
        expect(page.locator('.gallery-main img')).to_have_attribute('src',result['data']['url'])
        expect(page.locator('.image-attribution')).to_contain_text('QA replacement reference')
        assert api.request('/public/contents/product/en/'+slug)['code']==404
        ok('actual image replacement resets old attribution; publish shows saved new image and source; language isolation')
        reopened['status']='draft'
        assert api.request('/cms/contents/'+str(cid),'PUT',reopened,token)['code']==200
        assert api.request('/public/contents/product/zh-CN/'+slug)['code']==404
        assert not any(r['slug']==slug for r in api.request('/public/contents?kind=product&locale=zh-CN')['data']['rows'])
        ok('withdrawal removes gallery content from public detail and list')
        assert not errors,errors
        browser.close()
        ok('no browser JavaScript errors')
finally:
    if cid: api.request('/cms/contents/'+str(cid),'DELETE',token=token)
    api.request('/logout','POST',token=token)
print(len(checks),'focused gallery checks passed')
