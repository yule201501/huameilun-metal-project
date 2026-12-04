"""Crop the 1:2 portraits of the home "加工项目" section from client-owned site images.
Usage: python scripts/make-processing-portraits.py
Only crops and re-encodes; never upscales. Records sources and hashes in assets/processing/manifest.json.
"""
from pathlib import Path
import hashlib, json
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/'frontend/site/public/media'
OUTPUT=MEDIA/'processing'
MANIFEST=ROOT/'assets/processing/manifest.json'
# left offset of the crop; its width is half the source height, so the full height is kept at 1:2
ITEMS=[["machinery","机械类钣金","Machinery sheet metal",MEDIA/'equipment/laser-cutting-ai-refined.png',740,""],
       ["components","零配件钣金","Component sheet metal",MEDIA/'equipment/wire-cutting-ai-refined.png',650,""],
       ["electric-machines","电机类钣金","Electric machine sheet metal",MEDIA/'equipment/grooving-ai-refined.png',120,""],
       ["apparatus","器械类钣金","Apparatus sheet metal",MEDIA/'equipment/material-storage-ai-refined.png',550,""],
       ["telecom","电信设备类钣金","Telecom equipment sheet metal",MEDIA/'equipment/wire-cutting-ai-refined.png',230,""],
       ["food-medical","食品医疗类钣金","Food & medical sheet metal",MEDIA/'bending-worker-hero-ai.png',1490,""],
       ["electronic-enclosures","电子外壳钣金/不断电设备","Electronic enclosures / UPS equipment",MEDIA/'equipment/press-brake-ai-refined.png',20,""],
       ["bent-enclosures","各式金属曲折外壳","Bent metal enclosures",ROOT/'assets/factory-news/factory-history-ai.png',930,"主题配图（AI生成，素材来源见 docs/FACTORY-HISTORY-IMAGE.md），不是客户产品实拍"]]
USAGE='过渡配图：取自客户车间设备照片，不代表该类别实物；客户提供对应类别照片后按同名文件替换'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    rows=[]
    for code,zh,en,source,left,note in ITEMS:
        im=Image.open(source).convert('RGB')
        width=min(512,im.size[1]//2)
        assert left+width<=im.size[0],(code,'crop exceeds source width')
        box=[left,0,left+width,im.size[1]]
        target=OUTPUT/(code+'.webp')
        im.crop(box).save(target,'WEBP',quality=82,method=6)
        rows.append(dict(code=code,titleZh=zh,titleEn=en,sourceFile=source.relative_to(ROOT).as_posix(),sourceSha256=sha(source),
                         crop=box,url='/media/processing/'+code+'.webp',width=width,height=im.size[1],sha256=sha(target),
                         usage=note or USAGE))
        print(code,box,target.stat().st_size//1024,'KB')
    MANIFEST.parent.mkdir(parents=True,exist_ok=True)
    MANIFEST.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__': main()
