<script setup lang="ts">
import { equipmentImage, equipmentSrcset, headquartersImage, headquartersSrcset } from '~/utils/images'
const { t, link } = useLocale()
usePageSeo(t('关于华美伦','About HUAMEILUN'),t('华美伦位于广东佛山，专注家用与商用钣金制造。','HUAMEILUN manufactures residential and commercial sheet metal products in Foshan, Guangdong.'))
const equipment = computed(() => [
  { code: 'laser-cutting', image: equipmentImage('laser-cutting'), width: 1536, height: 1024, name: t("激光切割","Laser cutting"), description: t("从板材开料开始，为后续成型建立清晰的轮廓基础。","Clear sheet profiles provide the starting point for forming and assembly."), detail: t("依据产品图纸完成板材外形与孔位切割，为柜体面板、展架部件及标识牌等提供板件基础。开料后可衔接刨槽、折弯与装配，让设计要求逐步落实到具体部件。","Sheet outlines and openings are cut to the product drawing, preparing panels for cabinets, display stands and signage. The cut parts can then move into grooving, bending and assembly, carrying the design through to individual components.") },
  { code: 'grooving', image: equipmentImage('grooving'), width: 1536, height: 1024, name: t("刨槽加工","Grooving"), description: t("围绕折弯位置处理板材，为转角与折边成型做好准备。","Grooving prepares selected areas of a sheet for corners and folded edges."), detail: t("结合板件结构、材料厚度与外观要求安排刨槽位置，为后续折弯提供加工基础。刨槽与折弯工序相互配合，服务于柜体、包边及其他需要转角成型的钣金构件。","Groove locations are planned around the part geometry, sheet thickness and intended appearance. Working alongside the bending stage, this process supports cabinet parts, edge trims and other sheet metal components with formed corners.") },
  { code: 'press-brake', image: equipmentImage('press-brake'), width: 1536, height: 1024, name: t("折弯成型","Press brake forming"), description: t("将平面板件折弯成型，让材料逐步形成所需的立体结构。","Press brake forming turns flat sheets into three-dimensional components."), detail: t("按照图纸中的折边位置与成型顺序进行加工，形成侧板、折边、支撑件等结构。折弯后的部件继续衔接焊接与组装，为家用柜体和商业配套产品提供结构基础。","Bends are made according to the drawing and forming sequence to create side panels, flanges and supports. The formed parts then feed into welding and assembly for residential cabinetry and commercial fittings.") },
  { code: 'wire-cutting', image: equipmentImage('wire-cutting'), width: 1536, height: 1024, name: t("线切割","Wire cutting"), description: t("为细部轮廓与金属零部件加工提供配套，补充不同结构的加工需求。","Wire cutting adds a complementary process for detailed profiles and metal components."), detail: t("结合零部件图纸与材料情况安排加工，处理局部轮廓及配合部位。与板材切割、刨槽和折弯等工序形成互补，为产品细节与部件适配提供更多加工选择。","Processing is planned around the component drawing and material, addressing local profiles and mating features. Alongside sheet cutting, grooving and bending, it offers additional options for component details and fit.") }
])
const milestones = computed(() => [
  { period: t("2017","2017"), title: t("从五金配件起步","Starting with shower hardware"), description: t("在佛山创立，以淋浴房五金配件生产为起点，在制造实践中积累工艺与品质经验。","Founded in Foshan, with shower hardware as our starting point and hands-on manufacturing as the foundation for process and quality experience.") },
  { period: "2019", title: t("从配件到全工序加工能力","From components to full-process fabrication"), description: t("结合客户需求与行业发展，我们增加设备，从单一生产配件，发展到涵盖激光切割、线切割、刨槽、折弯、焊接、打磨、喷涂、组装的钣金加工全工序生产能力。","Responding to customer needs and industry developments, we added equipment and expanded beyond component manufacturing to a full sheet metal production process covering laser cutting, wire cutting, grooving, bending, welding, grinding, spray coating and assembly.") },
  { period: "2022", title: t("扩展商用钣金产品项目","Broadening commercial sheet metal product operations"), description: t("我们增加了商用钣金产品的生产项目，深入机箱机壳、机械设备、食品医疗等行业，为行业客户提供商用钣金产品解决方案。","We expanded into commercial sheet metal production, serving sectors including chassis and enclosures, machinery, food and medical industries with commercial sheet metal product solutions.") },
  { period: "2026", title: t("走向世界舞台","Stepping onto the world stage"), description: t("我们面向全球市场，将钣金材料、加工与生产实践中的经验分享给更多钣金从业者，在交流合作中精进技术，发现需求，提供更好的钣金解决方案。","Serving the global market, we share experience in sheet metal materials, fabrication and production with fellow industry professionals. Through exchange and collaboration, we refine our skills, identify needs and provide better sheet metal solutions.") }
])
const brandValues = computed(() => [
  { title: t("精于制造","Care in manufacturing"), description: t("从材料到工序，持续积累加工经验。","Building practical expertise in materials and fabrication.") },
  { title: t("品质同源","Consistent quality"), description: t("将配件制造中积累的品质意识延续到钣金产品。","Carrying the quality mindset of hardware manufacturing into sheet metal products.") },
  { title: t("适配为先","Practical fit"), description: t("围绕结构、用途与配套需求开展沟通。","Starting with structure, application and component requirements.") },
  { title: t("诚信共赢","Honest partnerships"), description: t("以坦诚沟通与经验分享，推动长期合作。","Supporting lasting cooperation through open communication and shared knowledge.") }
])
</script>
<template><section class="page-intro"><div class="container"><p class="eyebrow">HUAMEILUN / {{ t('关于华美伦','ABOUT') }}</p><h1>{{ t('精于制造，适配为先','Precision manufacturing. Practical fit.') }}</h1><p>{{ t('从五金配件出发，持续探索钣金产品的更多可能。','Building on hardware expertise to explore new possibilities in sheet metal.') }}</p></div></section><section class="container section about-grid"><div class="factory-image"><img class="about-photo" :src="headquartersImage" :srcset="headquartersSrcset" sizes="(max-width: 800px) calc(100vw - 36px), (max-width: 1100px) calc((100vw - 88px) * .52), 608px" :alt="t('华美伦厂房外观','HUAMEILUN premises')"/><span>{{ t('华美伦 · 佛山','HUAMEILUN · Foshan') }}</span></div><div><h2>{{ t('扎根佛山，专注钣金','Based in Foshan. Focused on sheet metal.') }}</h2><p>{{ t("华美伦创立于2017年，扎根广东佛山。我们从淋浴房五金配件生产起步，在配件制造中积累不锈钢材料、成型工艺与配套适配经验，逐步拓展至不锈钢型材及钣金加工。","Founded in 2017 in Foshan, Guangdong, HUAMEILUN began with shower hardware. Manufacturing these components built our experience in stainless steel materials, forming and fit, leading us into stainless steel profiles and sheet metal fabrication.") }}</p>
<p>{{ t("如今，我们形成了以家用与商用钣金为核心、自有配件配套支撑的业务格局。加工材料涵盖不锈钢、镀锌板与铁，生产环节从产品设计、打样延伸至开料、加工和组装，让产品需求与制造过程紧密衔接。","Today, our focus is residential and commercial sheet metal products, supported by our own hardware components. We work with stainless steel, galvanized sheet and iron, connecting product design and sampling with cutting, fabrication and assembly.") }}</p>
<p>{{ t("2023年，华美伦扩建家用金属产品项目，搭建完整产品生产线，面向全球客户拓展服务。同时，我们希望通过技术经验分享与行业交流，与更多钣金从业者共同进步。","In 2023, HUAMEILUN expanded its residential metal product operations and established a complete production line to serve customers worldwide. We also seek to share practical knowledge and learn alongside others in the sheet metal industry.") }}</p></div></section>
<section class="brand-history" aria-labelledby="brand-history-heading">
  <div class="container">
    <div class="brand-history-heading">
      <div><p class="eyebrow">{{ t('企业发展',"OUR STORY") }}</p><h2 id="brand-history-heading">{{ t('从配件制造，到多元钣金应用','From hardware to wider sheet metal applications') }}</h2><p>{{ t('以制造经验为基础，让产品、配套与服务逐步延伸。','Building on manufacturing experience to broaden our products, components and services.') }}</p></div>
      <dl class="company-facts">
        <div><dt>{{ t('场地面积','Site area') }}</dt><dd>8 000 <span>м²</span></dd></div>
        <div><dt>{{ t('员工人数','Employees') }}</dt><dd>86 <span>{{ t('人','people') }}</span></dd></div>
        <div><dt>{{ t('技术人员','Technical staff') }}</dt><dd>11 <span>{{ t('人','people') }}</span></dd></div>
      </dl>
    </div>
    <ol class="history-timeline"><li v-for="item in milestones" :key="item.period"><p class="history-period">{{ item.period }}</p><h3>{{ item.title }}</h3><p>{{ item.description }}</p></li></ol>
    <div class="brand-values"><div class="brand-values-heading"><p class="eyebrow">{{ t('品牌理念',"OUR VALUES") }}</p><h2>{{ t('让制造与合作，有共同的准则','Shared principles for manufacturing and partnership') }}</h2></div><div class="brand-values-grid"><article v-for="item in brandValues" :key="item.title"><h3>{{ item.title }}</h3><p>{{ item.description }}</p></article></div></div>
    <div class="brand-sharing"><p>{{ t('分享技术沉淀与生产经验，让交流成为共同进步的起点。','Sharing technical knowledge and production experience as a starting point for mutual progress.') }}</p><NuxtLink class="text-link" :to="link('/cases')">{{ t('走进技术分享','Explore technical insights') }} <span aria-hidden="true">↗</span></NuxtLink></div>
  </div>
</section>
<section class="section equipment-section" aria-labelledby="equipment-heading"><div class="container">
  <div class="equipment-header"><p class="eyebrow">{{ t('生产设备',"PRODUCTION EQUIPMENT") }}</p><h2 id="equipment-heading">{{ t('设备配套齐全，加工衔接有序','Equipment for each stage of fabrication') }}</h2><p>{{ t('激光切割、刨槽、折弯与线切割设备配套，覆盖板材开料、成型与细部加工，并衔接后续组装。','Laser cutting, grooving, press brake forming and wire cutting support sheet preparation, forming and detailed machining ahead of assembly.') }}</p></div>
  <div class="equipment-grid"><article v-for="(item,index) in equipment" :key="item.code" class="equipment-card"><div class="equipment-photo"><img :src="item.image" :srcset="equipmentSrcset(item.code)" sizes="(max-width: 700px) calc(100vw - 36px), (max-width: 800px) calc((100vw - 68px) * .47), (max-width: 1100px) calc((100vw - 80px) * .47), 559px" :alt="t('华美伦生产设备：','HUAMEILUN production equipment: ') + item.name" :width="item.width" :height="item.height" loading="lazy"/></div><div class="equipment-copy"><p class="equipment-index">{{ String(index + 1).padStart(2, '0') }} / {{ t('加工设备','PROCESS EQUIPMENT') }}</p><h3>{{ item.name }}</h3><p class="equipment-lead">{{ item.description }}</p><p class="equipment-detail">{{ item.detail }}</p></div></article></div>
  <div class="equipment-storage"><div class="equipment-photo"><img :src="equipmentImage('material-storage')" :srcset="equipmentSrcset('material-storage')" sizes="(max-width: 700px) calc(100vw - 36px), (max-width: 800px) calc((100vw - 68px) * .47), (max-width: 1100px) calc((100vw - 80px) * .47), 559px" :alt="t('华美伦仓位区与材料货架','Material racks in the HUAMEILUN storage area')" width="1536" height="1024" loading="lazy"/></div><div class="equipment-copy"><p class="equipment-index">05 / {{ t('生产配套','PRODUCTION SUPPORT') }}</p><h3>{{ t('仓位配套，支持生产周转','Storage that supports production') }}</h3><p class="equipment-lead">{{ t('材料有序归置，衔接取料、加工与后续周转。','Organized materials connect retrieval, processing and production flow.') }}</p><p class="equipment-detail">{{ t('仓位区为材料与部件提供分类存放空间，便于按需取用和整理。与各加工工序配套，支持板材开料、部件转运及后续组装，让生产现场的材料流转更清晰。','Dedicated storage provides space to sort materials and components for retrieval and handling. It supports sheet preparation, movement between processes and subsequent assembly, keeping material flow organized across the workshop.') }}</p></div></div>
</div></section><HomeServiceIcons/><section class="section pale"><div class="container"><p class="eyebrow">{{ t('制造流程',"MANUFACTURING PROCESS") }}</p><h2>{{ t('围绕产品，连接各道工序','A connected manufacturing process') }}</h2><div class="process-grid"><article v-for="[name,desc] in [[t('激光切割','Laser cutting'),t('根据设计图纸进行板材开料。','Sheet cutting based on the product drawing.')],[t('刨槽与折弯','Grooving & bending'),t('根据结构要求处理板材形态。','Forming sheet metal to the required structure.')],[t('焊接与组装','Welding & assembly'),t('完成组件连接与配套组装。','Joining components and assembling fittings.')],[t('打样沟通','Sample review'),t('在生产前确认结构与外观需求。','Reviewing construction and appearance before production.')]]" :key="name"><h3>{{ name }}</h3><p>{{ desc }}</p></article></div></div></section><section class="container section"><h2>{{ t('从您的需求出发','Start with your requirements') }}</h2><p>{{ t('告诉我们应用场景、产品尺寸、材质与预计数量。','Tell us about the application, dimensions, material and expected quantity.') }}</p><NuxtLink class="button" :to="link('/contact')">{{ t('联系华美伦','Contact HUAMEILUN') }}</NuxtLink></section></template>

<style scoped>
.equipment-section{padding-top:0}
#equipment-heading{scroll-margin-top:120px}
.equipment-header{max-width:840px;margin-bottom:40px}
.equipment-header>p:last-child{margin-top:18px}
.equipment-grid{display:flex;flex-direction:column;gap:0}
.equipment-card,.equipment-storage{display:grid;grid-template-columns:minmax(0,.94fr) minmax(0,1.06fr);gap:48px;align-items:center;min-width:0;padding:36px 0;border-bottom:1px solid var(--line)}
.equipment-card:first-child{padding-top:0}
.equipment-photo{position:relative;aspect-ratio:3/2;background:#eef1f2;min-width:0}
.equipment-photo img{display:block;width:100%;height:100%;object-fit:contain}
.equipment-copy{min-width:0;max-width:580px;padding-block:8px}
.equipment-copy .equipment-index{margin:0 0 14px;color:var(--red);font-size:.75rem;font-weight:600;letter-spacing:.12em}
.equipment-copy h3{font-size:1.75rem;line-height:1.35;margin:0 0 20px}
.equipment-copy .equipment-lead{font-size:1.05rem;line-height:1.8;color:var(--ink);margin:0 0 16px}
.equipment-copy .equipment-detail{font-size:.94rem;line-height:1.95;margin:0;color:var(--muted)}
@media(max-width:1100px){.equipment-card,.equipment-storage{gap:32px}.equipment-copy h3{font-size:1.5rem}}
@media(max-width:700px){.equipment-card,.equipment-storage{grid-template-columns:1fr;gap:24px;padding-block:28px}.equipment-card:first-child{padding-top:0}.equipment-copy{max-width:none;padding:0}.equipment-header{margin-bottom:28px}.equipment-copy h3{margin-bottom:16px}.equipment-copy .equipment-lead{font-size:1rem}}

.brand-history{background:var(--paper);padding:48px 0;margin-bottom:64px}
.brand-history-heading{display:grid;grid-template-columns:1.1fr 1fr;gap:48px;align-items:center}
.brand-history-heading h2{font-size:clamp(1.6rem,2.3vw,2rem);line-height:1.4}
.brand-history-heading>div>p:last-child{font-size:.9rem}
.company-facts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin:0}
.company-facts>div{border-left:1px solid #cbd3d7;padding-left:20px;min-width:0}
.company-facts dt{font-size:.8rem;color:var(--muted)}
.company-facts dd{margin:6px 0 0;font-size:clamp(1.5rem,2.4vw,2.2rem);line-height:1.3;font-weight:650;white-space:nowrap}
.company-facts dd span{font-size:.7rem;font-weight:400;color:var(--muted)}
.history-timeline{list-style:none;padding:0;margin:40px 0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px}
.history-timeline li{border-top:2px solid #cbd3d7;padding-top:18px;min-width:0}
.history-timeline li:first-child{border-color:var(--red)}
.history-timeline .history-period{color:var(--red);font-size:.9rem;font-weight:650;letter-spacing:.04em;margin:0 0 14px}
.history-timeline h3{font-size:1.08rem;line-height:1.5}
.history-timeline li>p:last-child{font-size:.87rem;line-height:1.9;margin-top:10px}
.brand-values{border-top:1px solid var(--line);padding-top:32px}
.brand-values-heading .eyebrow{margin-bottom:10px}
.brand-values-heading h2{font-size:1.4rem}
.brand-values-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px;margin-top:24px}
.brand-values-grid h3{font-size:1rem}
.brand-values-grid p{font-size:.85rem;line-height:1.8;margin-top:8px}
.brand-sharing{display:flex;justify-content:space-between;align-items:center;gap:24px;border-top:1px solid var(--line);margin-top:28px;padding-top:20px}
.brand-sharing p{font-size:.85rem;margin:0}
.brand-sharing a{flex-shrink:0;display:inline-flex;align-items:center;gap:12px;min-height:44px}
@media(max-width:1100px){.brand-history-heading{grid-template-columns:1fr;gap:28px}.company-facts{max-width:620px}.history-timeline,.brand-values-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.brand-history{padding:32px 0;margin-bottom:40px}.company-facts{gap:12px}.company-facts>div{padding-left:10px}.company-facts dt{font-size:.72rem}.company-facts dd{font-size:1.5rem}.history-timeline{grid-template-columns:1fr;margin-block:28px;gap:24px}.brand-values-grid{gap:24px 18px}.brand-sharing{align-items:flex-start;flex-direction:column;gap:8px}}
</style>
