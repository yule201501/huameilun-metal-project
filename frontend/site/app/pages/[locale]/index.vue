<script setup lang="ts">
const { t, link } = useLocale()
usePageSeo(t('家用与商用钣金制造','Residential & commercial sheet metal'), t('华美伦专注家用与商用钣金制造，提供淋浴房、柜体、展架、标识牌等产品系列。','Explore residential and commercial sheet metal products from HUAMEILUN.'))
const groups = computed(() => [
  { label: t('家用系列','Residential'), en: t('家用系列','FOR LIVING'), title: t('让金属融入生活','Metal, made for living.'), text: t('淋浴房 / 衣柜 / 酒柜 / 书柜 / 户外橱柜','Shower rooms / Wardrobes / Wine cabinets / Bookcases / Outdoor kitchens'), family: 'home' },
  { label: t('商用系列','Commercial'), en: t('商用系列','FOR BUSINESS'), title: t('为商业空间而造','Made for working spaces.'), text: t('展架 / 标识牌 / 货架 / 商橱 / 厨余回收垃圾桶','Display stands / Signage / Shelving / Commercial cabinets / Recycling bins'), family: 'commercial' }
])
const productionCapabilities = computed(() => [
  { code: 'laser-cutting', name: t('激光切割','Laser cutting'), description: t('按图开料，完成板件轮廓与孔位加工。','Sheet profiles and openings cut to the product drawing.') },
  { code: 'grooving', name: t('刨槽加工','Grooving'), description: t('处理折弯位置，为转角与折边做好准备。','Preparing bend locations for corners and folded edges.') },
  { code: 'press-brake', name: t('折弯成型','Press brake forming'), description: t('从平面板件到立体结构，衔接后续组装。','Forming flat sheets into components ready for assembly.') },
  { code: 'wire-cutting', name: t('线切割','Wire cutting'), description: t('补充细部轮廓与零部件的加工需求。','Supporting detailed profiles and component machining.') }
])
</script>
<template>
  <section class="hero hero-process"><img class="hero-scene" src="/media/bending-worker-hero-ai.png" :alt="t('工人在红灰色折弯机前定位金属板材','Worker positioning sheet metal at a red and gray press brake')" width="1904" height="832" fetchpriority="high" decoding="async"/><div class="container hero-grid"><div class="hero-copy"><p class="eyebrow light">{{ t('钣金制造',"SHEET METAL MANUFACTURING") }}</p><h1>{{ t('以金属工艺','Precision in metal.') }}<br/><span>{{ t('构筑生活与商业空间','Possibilities in every space.') }}</span></h1><p class="hero-lead">{{ t('从家用柜体到商业配套，华美伦专注钣金制造，将产品设计与加工需求连接起来。','From residential cabinets to commercial fittings, HUAMEILUN brings product design and sheet metal manufacturing together.') }}</p><div class="actions"><NuxtLink class="button" :to="link('/products')">{{ t('探索产品系列','Explore our products') }}</NuxtLink><NuxtLink class="button outline" :to="link('/contact')">{{ t('沟通定制需求','Discuss your project') }}</NuxtLink></div><p class="hero-note">{{ t('家用钣金 / 商用钣金 / 标品单元柜','Residential / Commercial / Modular cabinetry') }}</p></div></div></section>
  <div class="container capabilities"><div v-for="[label,value] in [[t('材料方向','Materials'),t('不锈钢 · 镀锌板 · 铁','Stainless steel · Galvanized steel · Iron')],[t('产品应用','Applications'),t('家用空间与商业配套','Residential & commercial spaces')],[t('加工流程','Process'),t('设计 · 打样 · 加工 · 组装','Design · Sampling · Fabrication · Assembly')]]" :key="label"><span>{{ label }}</span><strong>{{ value }}</strong></div></div>
  <HomeProcessing/>
  <section class="section container"><div class="section-heading"><div><p class="eyebrow">{{ t('产品系列',"OUR COLLECTIONS") }}</p><h2>{{ t('两大系列，多元应用','Two collections. Many applications.') }}</h2></div><p>{{ t('围绕空间用途选择产品，再根据材质、尺寸与表面效果细化需求。','Start with your application, then define materials, dimensions and finishes.') }}</p></div><div class="collection-grid"><NuxtLink v-for="group in groups" :key="group.family" :to="{ path: link('/products'), query: { family: group.family } }" class="collection"><div class="collection-top"><span class="eyebrow">{{ group.en }}</span><span class="pill">{{ group.label }}</span></div><h3>{{ group.title }}</h3><p>{{ group.text }}</p><div class="collection-line"></div><span class="text-link">{{ t('查看系列','View collection') }}</span></NuxtLink></div></section>
  <section class="about-band"><div class="container about-grid"><div class="factory-image"><img src="/media/headquarters-ai-refined.png" :alt="t('华美伦厂房外观','HUAMEILUN premises')" loading="lazy"/><span>{{ t('华美伦 · 佛山','HUAMEILUN · Foshan') }}</span></div><div><p class="eyebrow">{{ t('关于华美伦',"ABOUT HUAMEILUN") }}</p><h2>{{ t('深耕钣金制造','Grounded in manufacturing.') }}<br/>{{ t('关注每一处适配','Focused on fit.') }}</h2><p>{{ t('华美伦2017年创立于广东佛山，从淋浴房五金配件起步，逐步拓展不锈钢型材与钣金加工。2023年扩建家用金属产品项目，以自有配件配套支撑家用与商用产品，将设计、打样、加工与组装衔接起来。','Founded in Foshan in 2017, HUAMEILUN grew from shower hardware into stainless steel profiles and sheet metal fabrication. In 2023, we expanded residential metal product production. Our own hardware components support residential and commercial products, connecting design, sampling, fabrication and assembly.') }}</p><NuxtLink class="button dark" :to="link('/about')">{{ t('了解华美伦','Meet HUAMEILUN') }}</NuxtLink></div></div></section>
  <section class="home-equipment" aria-labelledby="home-equipment-heading">
    <div class="container">
      <div class="home-equipment-heading">
        <div><p class="eyebrow">{{ t('制造能力',"MANUFACTURING CAPABILITIES") }}</p><h2 id="home-equipment-heading">{{ t('设备配套齐全，加工环环衔接','Equipped for each stage of fabrication.') }}</h2><p class="home-equipment-intro">{{ t('从板材开料到成型加工，让产品需求落实到每一道工序。','From sheet preparation to forming, connecting your requirements with each stage of production.') }}</p></div>
        <NuxtLink class="text-link home-equipment-link" :to="{ path: link('/about'), hash: '#equipment-heading' }">{{ t('了解加工能力','Explore our capabilities') }}<span aria-hidden="true">↗</span></NuxtLink>
      </div>
      <div class="home-equipment-grid">
        <article v-for="(item,index) in productionCapabilities" :key="item.code" class="home-equipment-card">
          <div class="home-equipment-photo"><img :src="'/media/equipment/' + item.code + '-ai-refined.png'" :alt="item.name + t('设备',' equipment')" width="1536" height="1024" loading="lazy" decoding="async"/></div>
          <div class="home-equipment-copy"><span class="home-equipment-number">{{ String(index + 1).padStart(2,'0') }}</span><h3>{{ item.name }}</h3><p>{{ item.description }}</p></div>
        </article>
      </div>
      <div class="home-storage">
        <img src="/media/equipment/material-storage-ai-refined.png" :alt="t('华美伦仓位区','HUAMEILUN material storage')" width="1536" height="1024" loading="lazy" decoding="async"/>
        <div class="home-storage-copy"><h3>{{ t('仓位配套，支持生产周转','Storage that supports production') }}</h3><p>{{ t('材料与部件有序归置，衔接取料、加工与组装。','Organized materials and components support retrieval, processing and assembly.') }}</p></div>

      </div>
    </div>
  </section>
  <HomeServices/>
  <section class="section container"><div class="section-heading"><div><p class="eyebrow">{{ t('从构想到生产',"FROM IDEA TO PRODUCTION") }}</p><h2>{{ t('从需求开始，让制造有据可循','A clear path from idea to production.') }}</h2></div></div><div class="process-grid"><article v-for="[heading,body] in [[t('需求沟通','Define'),t('提供用途、尺寸、材质与预计数量。','Share the application, dimensions, materials and quantity.')],[t('方案确认','Develop'),t('沟通结构设计、工艺与表面处理。','Discuss construction, fabrication and surface finishes.')],[t('打样评估','Sample'),t('通过样品核对外观、结构与装配。','Review appearance, structure and assembly with a sample.')],[t('生产交付','Produce'),t('按双方确认的方案安排加工与组装。','Manufacture and assemble to the agreed specification.')]]" :key="heading"><h3>{{ heading }}</h3><p>{{ body }}</p></article></div></section>
  <section class="cta"><div class="container"><p class="eyebrow light">{{ t('携手合作',"LET’S BUILD SOMETHING") }}</p><h2>{{ t('有一个金属产品想法？','Have a metal product in mind?') }}</h2><p>{{ t('从一份需求开始，一起讨论合适的制造方案。','Let’s start with your requirements and explore the right manufacturing approach.') }}</p><NuxtLink class="button white" :to="link('/contact')">{{ t('提交项目询盘','Start an enquiry') }}</NuxtLink></div></section>
</template>

<style scoped>
.hero-process{position:relative;isolation:isolate}
.hero-scene{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:right center;z-index:-2}
.hero-process::after{content:'';position:absolute;inset:0;background:linear-gradient(90deg,rgba(10,20,26,.93) 0%,rgba(10,20,26,.82) 24%,rgba(10,20,26,.55) 43%,rgba(10,20,26,.08) 66%,transparent 85%);z-index:-1;pointer-events:none}
.hero-process .hero-grid{grid-template-columns:1fr;min-height:clamp(600px,43vw,760px);padding-block:80px}
.hero-process .hero-copy{max-width:560px;width:46%}
.hero-process .hero-lead{color:#e0e6e9}
.hero-process .hero-note{color:#c1cbd1}
@media(max-width:800px){
.hero-scene{position:relative;inset:auto;display:block;z-index:0;height:clamp(240px,52vw,400px);object-position:right center}
.hero-process::after{display:none}
.hero-process .hero-grid{display:block;min-height:0;padding-block:34px 25px}
.hero-process .hero-copy{max-width:none;width:100%}
}
@media(min-width:801px){
.about-band{padding-block:0}
.about-band .factory-image img{display:block}
}

.home-equipment{padding:48px 0 56px}
.home-equipment-heading{display:flex;align-items:flex-end;justify-content:space-between;gap:32px;margin-bottom:24px}
.home-equipment-heading .eyebrow{margin-bottom:10px}
.home-equipment-heading h2{font-size:clamp(1.6rem,2.3vw,2rem)}
.home-equipment-intro{font-size:.9rem;margin-top:10px;max-width:740px}
.home-equipment-link{display:inline-flex;align-items:center;gap:16px;flex-shrink:0;min-height:44px}
.home-equipment-link:hover{color:var(--ink);border-color:var(--ink)}
.home-equipment-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:18px}
.home-equipment-card{min-width:0;border:1px solid var(--line);background:#fff}
.home-equipment-photo{aspect-ratio:3/2;background:var(--paper)}
.home-equipment-photo img{width:100%;height:100%;object-fit:contain}
.home-equipment-copy{position:relative;padding:18px 18px 20px}
.home-equipment-number{display:block;margin-bottom:8px;font-size:.72rem;font-weight:600;letter-spacing:.1em;color:var(--red)}
.home-equipment-copy h3{font-size:1.1rem;line-height:1.4;letter-spacing:-.02em}
.home-equipment-copy p{margin-top:8px;font-size:.85rem;line-height:1.75}
.home-storage{display:grid;grid-template-columns:144px minmax(0,1fr);align-items:center;gap:24px;background:var(--paper);margin-top:18px;padding-right:24px}
.home-storage>img{width:144px;height:96px;object-fit:contain}
.home-storage-copy{padding-block:16px;min-width:0}
.home-storage h3{font-size:1rem;line-height:1.45}
.home-storage-copy p{font-size:.85rem;margin-top:6px}
@media(max-width:1000px){
.home-equipment-heading{align-items:flex-start;flex-direction:column;gap:12px}
.home-equipment-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.home-storage{grid-template-columns:144px minmax(0,1fr);gap:0 20px;padding-right:20px}
}
@media(max-width:600px){
.home-equipment{padding:32px 0 40px}
.home-equipment-heading{margin-bottom:18px}
.home-equipment-grid{gap:12px}
.home-equipment-copy{padding:12px}
.home-equipment-copy h3{font-size:1rem}
.home-equipment-copy p{font-size:.8rem;line-height:1.65}
.home-storage{grid-template-columns:108px minmax(0,1fr);gap:0 14px;padding-right:12px;margin-top:12px}
.home-storage>img{width:108px;height:72px}
.home-storage-copy{padding-block:12px}
.home-storage h3{font-size:.9rem}
.home-storage-copy p{font-size:.78rem}
}
</style>
