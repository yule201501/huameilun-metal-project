
"""Import the reviewed client product photographs into the isolated local CMS.
Usage: python scripts/import-client-products.py
Preserves source files and existing reference galleries; backs up local CMS content.
"""
from pathlib import Path
import datetime, hashlib, importlib.util, json, subprocess, uuid
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT.parent/'客户资料/产品/钣金产品图片/客户产品图片'
ASSETS=ROOT/'assets/client-products'
CATEGORIES=[["kitchen-cabinets","home","不锈钢橱柜","Stainless steel kitchens","厨房柜体与收纳组合，可结合空间尺寸沟通布局。","Kitchen cabinetry and storage layouts tailored to the available space."],["floor-drains","home","地漏","Floor drains","条形排水部件，结合铺装与排水位置沟通尺寸。","Linear drainage components planned around floor finishes and drain locations."],["wall-niches","home","壁龛","Wall niches","嵌入式收纳结构，结合墙体空间与分层需求沟通。","Recessed storage arranged around wall dimensions and shelving needs."],["mirror-frames","home","浴室镜框","Bathroom mirror frames","金属镜框外形与边框配套，可沟通尺寸和表面效果。","Metal mirror surrounds with project-specific dimensions and finishes."],["lighting-profiles","commercial","灯饰型材","Lighting profiles","灯饰配套金属型材，按截面与安装需求沟通。","Metal profiles for lighting applications, discussed by section and mounting needs."],["decorative-trims","commercial","装饰型材","Decorative trims","用于空间收边与装饰的金属型材。","Metal profiles for architectural edges and decorative details."],["metal-doors","home","金属门与门框","Metal doors & frames","门扇、门框及推拉结构，结合洞口与使用场景沟通。","Door panels, frames and sliding configurations for different openings."]]
IMAGES=[[1,"commercial-cabinets","烤炉与水槽组合柜，具体应用配置需沟通","Grill and sink cabinet layout; application and fittings to be discussed"],[2,"signage","壁挂式金属标识牌","Wall-mounted metal sign"],[3,"kitchen-cabinets","抽屉式不锈钢橱柜组合","Stainless steel kitchen cabinet and drawer layout"],[4,"kitchen-cabinets","一字形不锈钢厨房柜体","Linear stainless steel kitchen cabinetry"],[5,"kitchen-cabinets","厨房柜体与岛台搭配","Kitchen cabinetry and island arrangement"],[6,"floor-drains","条形地漏铺装效果","Linear floor drain in a tiled setting"],[7,"floor-drains","条形地漏结构展示","Linear floor drain detail"],[8,"wall-niches","分层浴室壁龛","Shelved bathroom niche"],[9,"wall-niches","嵌入式壁龛收纳","Recessed niche storage"],[10,"mirror-frames","弧形与矩形金属镜框","Curved and rectangular metal mirror frames"],[11,"mirror-frames","矩形金属镜框","Rectangular metal mirror frame"],[12,"shower-rooms","黑色边框淋浴房","Black-framed shower enclosure"],[13,"shower-rooms","淋浴隔断与门框搭配","Shower partition and frame arrangement"],[14,"lighting-profiles","灯饰配套金属型材截面与表面效果","Sections and finishes of metal profiles for lighting"],[15,"metal-doors","多扇玻璃推拉门与金属门框","Multi-panel sliding glass door with metal frame"],[16,"decorative-trims","金属收边与装饰型材","Metal edge and decorative trim profiles"],[17,"metal-doors","竖向格栅双开门","Double gate with vertical slats"],[18,"metal-doors","金属入户门外观","Metal entrance door design"],[19,"metal-doors","双开门门扇与装饰细节","Double door panels and decorative details"],[20,"metal-doors","庭院格栅门","Slatted courtyard gate"]]
spec=importlib.util.spec_from_file_location('api',ROOT/'scripts/check-api.py')
api=importlib.util.module_from_spec(spec);spec.loader.exec_module(api)
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def rows(locale,token):
    result=[];page=1
    while True:
        data=api.request('/cms/contents?kind=product&locale='+locale+'&page='+str(page),token=token)['data']
        result+=data['rows']
        if len(result)>=data['total']: return result
        page+=1
def main():
    files=sorted(p for p in SOURCE.rglob('*') if p.is_file())
    assert len(files)==20,'Re-review source inventory before importing changed files'
    ASSETS.mkdir(parents=True,exist_ok=True)
    if (ASSETS/'manifest.json').exists():
        for item in json.loads((ASSETS/'manifest.json').read_text(encoding='utf-8')):
            source=SOURCE/item['sourcePath']
            assert source.is_file() and hashlib.sha256(source.read_bytes()).hexdigest()==item['sourceSha256'], 'Source changed; review mapping before re-importing'
    reviewed=[]
    for number,code,zh,en in IMAGES:
        source=files[number-1]
        im=ImageOps.exif_transpose(Image.open(source)).convert('RGB')
        original=list(im.size)
        im.thumbnail((1600,1600),Image.Resampling.LANCZOS)
        dest=ASSETS/(code+'-'+str(number).zfill(2)+'.png')
        im.save(dest,optimize=True)
        assert dest.stat().st_size<5*1024*1024
        reviewed.append(dict(category=code,file=dest.name,sourcePath=str(source.relative_to(SOURCE)),sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),width=im.width,height=im.height,originalSize=original,captionZh=zh,captionEn=en))
    write(ASSETS/'manifest.json',reviewed)
    backup=ROOT/'runtime/backups'/('client-products-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sql')
    backup.parent.mkdir(parents=True,exist_ok=True)
    with backup.open('wb') as stream:
        subprocess.run(api.COMPOSE+['exec','-T','mysql','sh','-c','MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --no-tablespaces --single-transaction -uhuameilun huameilun cms_category cms_content cms_schema_version'],stdout=stream,check=True)
    api.mysql((ROOT/'deploy/sql/05_client_product_categories.sql').read_text(encoding='utf-8'))
    creds=dict(line.split('=',1) for line in (ROOT/'runtime/admin-credentials.txt').read_text().splitlines())
    token=api.login(creds['username'],creds['password'])
    cachefile=ROOT/'runtime/client-product-import.json'
    cache=json.loads(cachefile.read_text()) if cachefile.exists() else {'uploads':{},'contents':{}}
    try:
        for image in reviewed:
            key=image['sha256']
            if key not in cache['uploads']:
                boundary='hml-'+uuid.uuid4().hex
                payload=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="client-product.png"\r\nContent-Type: image/png\r\n\r\n'.encode()+(ASSETS/image['file']).read_bytes()+f'\r\n--{boundary}--\r\n'.encode())
                response=api.request('/cms/media','POST',payload,token,'multipart/form-data; boundary='+boundary)
                assert response['code']==200,response.get('msg')
                cache['uploads'][key]=response['data']['url']
                write(cachefile,cache)
        now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y-%m-%d %H:%M:%S')
        for locale in ['zh-CN','en']:
            contents=rows(locale,token)
            for code in dict.fromkeys(i['category'] for i in reviewed):
                current=next((r for r in contents if r['slug']==code and r['category']==code),None)
                if current:
                    row=json.loads(json.dumps(current))
                else:
                    category=next(c for c in CATEGORIES if c[0]==code)
                    row=dict(kind='product',locale=locale,slug=code,category=code,title=category[2 if locale=='zh-CN' else 3],summary=category[4 if locale=='zh-CN' else 5],body=(category[4]+'\n图片由客户提供，用于展示产品外观与应用方向。材质牌号、尺寸、安装方式和表面处理需结合具体项目确认。请提供图纸、使用场景及预计数量，便于沟通加工方案。' if locale=='zh-CN' else category[5]+'\nImages supplied by the client illustrate product appearance and applications. Material grades, dimensions, mounting and finishes are subject to project review. Share drawings, the application and expected quantity to discuss fabrication.'),cover='',gallery=[],status='published',publishedAt=now)
                gallery=[dict(url=cache['uploads'][i['sha256']],caption=i['captionZh' if locale=='zh-CN' else 'captionEn'],source='客户提供的产品图片' if locale=='zh-CN' else 'Product images supplied by the client',sourcePage=None,reference=False) for i in reviewed if i['category']==code]
                existing=row['gallery']
                if row['cover'] and not any(i['url']==row['cover'] for i in existing):
                    existing=[dict(url=row['cover'],caption=row['title'],source='',sourcePage=None,reference=False)]+existing
                for image in existing:
                    if not any(i['url']==image['url'] for i in gallery):
                        gallery.append({k:image[k] for k in ['url','caption','source','sourcePage','reference']})
                assert len(gallery)<=12,code
                row.update(cover=gallery[0]['url'],gallery=gallery)
                if current:
                    latest=api.request('/cms/contents/'+str(row['id']),token=token)['data']
                    assert latest==current,'Product changed during import: '+code
                response=api.request('/cms/contents'+('/'+str(row['id']) if current else ''),'PUT' if current else 'POST',row,token)
                assert response['code']==200,response.get('msg')
                if not current: row=next(r for r in rows(locale,token) if r['slug']==code)
                saved=api.request('/cms/contents/'+str(row['id']),token=token)['data']
                assert saved['cover']==gallery[0]['url']
                assert [i['url'] for i in saved['gallery']]==[i['url'] for i in gallery]
                public=api.request('/public/contents/product/'+locale+'/'+code)['data']
                assert public['cover']==saved['cover']
                cache['contents'][locale+'/'+code]=saved
                write(cachefile,cache)
                print(locale,code,len(gallery),'images saved, reopened and public',flush=True)
        print('Imported 20 client images across 10 collections in both languages. Backup:',backup.relative_to(ROOT))
    finally:
        api.request('/logout','POST',token=token)
if __name__=='__main__': main()
