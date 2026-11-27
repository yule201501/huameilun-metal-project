from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='chrome')
    page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
    page.goto('http://127.0.0.1:3000/zh-CN',wait_until='networkidle')
    page.screenshot(path=str(root/'runtime/home-desktop.png'),full_page=True)
    print(page.locator('h1,h2,nav a,button').all_text_contents())
    page.set_viewport_size({'width':390,'height':844})
    page.screenshot(path=str(root/'runtime/home-mobile.png'),full_page=True)
    print('Mobile horizontal overflow:',page.evaluate('document.documentElement.scrollWidth > innerWidth'))
    page.goto('http://127.0.0.1:5173/admin/',wait_until='networkidle')
    print('ADMIN:',page.locator('h1,h2,h3,button,input').evaluate_all('(els)=>els.map(e=>({tag:e.tagName,text:e.textContent,placeholder:e.getAttribute("placeholder")}))'))
    page.screenshot(path=str(root/'runtime/admin-login.png'),full_page=True)
    browser.close()
