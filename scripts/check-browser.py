from pathlib import Path
import importlib.util, json, subprocess, uuid
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('api_checks',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
SITE='http://127.0.0.1:3000'
ADMIN='http://127.0.0.1:5173/admin'
passed=[]
def ok(name): passed.append(name);print('PASS',name,flush=True)
credentials=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
slug='browser-qa-'+uuid.uuid4().hex
token=None
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='chrome')
    context=browser.new_context(viewport={'width':1440,'height':1000})
    page=context.new_page()
    js_errors=[]
    page.on('pageerror',lambda e:js_errors.append(str(e)))
    try:
        for lang in ['zh-CN','en']:
            for path in ['', '/products','/products/outdoor-kitchens','/about','/news','/cases','/contact','/privacy']:
                response=page.goto(SITE+'/'+lang+path,wait_until='networkidle')
                assert response.status==200,(lang,path,response.status)
                expect(page.locator('h1')).to_be_visible()
                assert page.locator('html').get_attribute('lang')==lang
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
            ok(lang+' routes, language, layout and direct refresh')
        page.goto(SITE+'/zh-CN/products?category=outdoor-kitchens',wait_until='networkidle')
        expect(page.locator('.content-card')).to_have_count(1)
        page.get_by_role('link',name='Switch to English').click()
        expect(page).to_have_url(SITE+'/en/products')
        ok('language switch retains section')
        page.goto(SITE+'/en/products?family=home',wait_until='networkidle')
        expect(page.locator('.content-card')).to_have_count(min(12,api.request('/public/contents?kind=product&locale=en&family=home')['data']['total']))
        page.get_by_label('Search content').fill('no-such-product')
        page.get_by_role('button',name='Search',exact=True).click()
        expect(page.get_by_role('heading',name='No content yet')).to_be_visible()
        ok('family filter and search empty state')
        page.set_viewport_size({'width':390,'height':844})
        for lang in ['zh-CN','en']:
            for path in ['', '/products','/products/outdoor-kitchens','/contact']:
                page.goto(SITE+'/'+lang+path,wait_until='networkidle')
                assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'),(lang,path)
            ok(lang+' mobile layouts without horizontal overflow')
        page.goto(SITE+'/zh-CN',wait_until='networkidle')
        page.get_by_role('button',name='菜单',exact=True).click()
        expect(page.get_by_role('navigation',name='主导航')).to_be_visible()
        page.get_by_role('navigation',name='主导航').get_by_role('link',name='产品中心').click()
        expect(page).to_have_url(SITE+'/zh-CN/products')
        expect(page.get_by_role('button',name='菜单',exact=True)).to_have_attribute('aria-expanded','false')
        ok('mobile navigation opens and closes after routing')
        page.goto(SITE+'/en/contact',wait_until='networkidle')
        page.get_by_label('Name *',exact=True).fill('Browser QA')
        page.get_by_label('Email *',exact=True).fill('browser-qa@example.invalid')
        page.get_by_label('Project requirements *',exact=True).fill('Local browser test enquiry for modular cabinets.')
        page.get_by_role('checkbox').check()
        page.route('**/api/public/inquiries',lambda route:route.fulfill(status=503,content_type='application/json',body='{"message":"QA failure"}'))
        page.get_by_role('button',name='Submit enquiry').click()
        expect(page.get_by_role('alert')).to_be_visible()
        expect(page.get_by_label('Email *',exact=True)).to_have_value('browser-qa@example.invalid')
        ok('failed enquiry preserves input and shows real error')
        page.unroute('**/api/public/inquiries')
        page.get_by_role('button',name='Submit enquiry').click()
        expect(page.get_by_role('heading',name='Your enquiry has been saved')).to_be_visible()
        ok('browser enquiry submission succeeds against real backend')
        page.set_viewport_size({'width':1440,'height':1000})
        with page.expect_response(lambda r:'/api/captchaImage' in r.url) as cap:
            page.goto(ADMIN+'/',wait_until='networkidle')
        captcha=cap.value.json()
        answer=subprocess.run(api.COMPOSE+['exec','-T','redis','sh','-c','REDISCLI_AUTH="$HML_REDIS_PASSWORD" redis-cli --raw GET "$1"','sh','captcha_codes:'+captcha['uuid']],check=True,capture_output=True,encoding='utf-8').stdout.strip()
        page.get_by_placeholder('密码',exact=True).fill(credentials['password'])
        page.get_by_placeholder('验证码',exact=True).fill(str(json.loads(answer)))
        page.get_by_role('button',name='登 录').click()
        expect(page.get_by_role('heading',name='华美伦 · 内容工作台')).to_be_visible(timeout=20000)
        token=next(c['value'] for c in context.cookies() if c['name']=='Admin-Token')
        ok('actual admin login with captcha')
        page.goto(ADMIN+'/cms/inquiries',wait_until='networkidle')
        expect(page.get_by_role('cell',name='browser-qa@example.invalid',exact=True)).to_be_visible()
        ok('submitted browser enquiry visible to staff')
        page.goto(ADMIN+'/cms/products?kind=product',wait_until='networkidle')
        expect(page.get_by_role('heading',name='产品管理')).to_be_visible()
        page.get_by_role('button',name='新增内容').click()
        dialog=page.get_by_role('dialog')
        dialog.get_by_label('标题',exact=True).fill('Browser QA product')
        dialog.get_by_label('URL 标识（例如 outdoor-kitchens；发布后修改会改变链接）').fill(slug)
        category=dialog.locator('.el-form-item').filter(has=page.locator('label',has_text='产品分类'))
        category.locator('.el-select').click()
        page.get_by_role('option',name='户外橱柜',exact=True).click()
        dialog.get_by_label('摘要',exact=True).fill('Browser QA summary')
        dialog.get_by_label('正文（纯文本）').fill('Browser QA body saved through the form.')
        with page.expect_response(lambda r:'/api/cms/media' in r.url and r.request.method=='POST') as uploaded:
            dialog.locator('input[type=file]').first.set_input_files(str(ROOT/'frontend/site/public/media/headquarters-ai-refined.png'))
        upload_result=uploaded.value.json()
        assert upload_result['code']==200,upload_result
        expect(dialog.locator('.el-image img')).to_be_visible()
        with page.expect_response(lambda r:r.url.endswith('/api/cms/contents') and r.request.method=='POST') as saved:
            dialog.get_by_role('button',name='保存',exact=True).click()
        assert saved.value.json()['code']==200
        expect(dialog).not_to_be_visible()
        row=page.get_by_role('row').filter(has=page.get_by_role('cell',name='Browser QA product',exact=True))
        row.get_by_role('button',name='编辑',exact=True).click()
        expect(dialog.get_by_label('标题',exact=True)).to_have_value('Browser QA product')
        expect(dialog.locator('.el-image img')).to_be_visible()
        publish=dialog.locator('.el-form-item').filter(has=page.locator('label',has_text='发布状态'))
        publish.locator('.el-select').click()
        page.get_by_role('option',name='已发布',exact=True).click()
        with page.expect_response(lambda r:'/api/cms/contents/' in r.url and r.request.method=='PUT') as published:
            dialog.get_by_role('button',name='保存',exact=True).click()
        assert published.value.json()['code']==200
        expect(dialog).not_to_be_visible()
        page.screenshot(path=str(ROOT/'runtime/admin-products.png'),full_page=True)
        page.goto(SITE+'/zh-CN/products/'+slug,wait_until='networkidle')
        expect(page.get_by_role('heading',name='Browser QA product')).to_be_visible()
        image=page.locator('.gallery-main img')
        expect(image).to_be_visible()
        assert image.evaluate('(img)=>img.complete && img.naturalWidth > 0')
        ok('admin create, upload, save, reopen and publish reach public SSR detail')
        assert not js_errors,js_errors
        ok('no browser JavaScript exceptions')
    finally:
        api.mysql(f"DELETE FROM cms_content WHERE slug='{slug}'; DELETE FROM cms_inquiry WHERE email='browser-qa@example.invalid';")
        if token: api.request('/logout','POST',{},token)
        browser.close()
(ROOT/'runtime/browser-checks.json').write_text(json.dumps({'passed':len(passed),'checks':passed},indent=2),encoding='utf-8')
print(f'{len(passed)} browser checks passed.')
