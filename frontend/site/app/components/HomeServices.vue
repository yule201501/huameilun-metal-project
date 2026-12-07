<script setup lang="ts">
const { zh, t } = useLocale()
// Pages that show this section pass their own id so each heading stays unique within the page.
withDefaults(defineProps<{ headingId?: string }>(), { headingId: 'home-services-heading' })
// Same two-tone centred title as the processing section above: neutral first half, accent second half.
const title = computed(() => [t('加工','Processing'), t('能力','capabilities')])
// Line icons drawn for this section, 64x64 grid, ink stroke on the light band.
const icons: Record<string, string> = {
  laser: '<path d="M14 5h36"/><rect x="25" y="5" width="14" height="10" rx="2"/><path d="M27 15h10l-5 7z"/><path d="M32 26v19" stroke-dasharray="1.5 4.5"/><rect x="8" y="49" width="48" height="8" rx="1.5"/><path d="M23 43l-5-3M41 43l5-3M24 47l-6 1M40 47l6 1"/>',
  grooving: '<path d="M6 56V41h17l9 8 9-8h17v15z"/><circle cx="32" cy="27" r="7"/><path d="M32 8v12"/><path d="M18 33l-4-3M46 33l4-3M17 40h-5M47 40h5"/>',
  'press-brake': '<path d="M14 8h36M22 8h20v15l-10 8-10-8z"/><path d="M10 54l22-16 22 16"/><path d="M6 61V54h52v7"/>',
  wire: '<rect x="26" y="6" width="12" height="9" rx="1.5"/><path d="M32 15v24"/><path d="M10 36h13v7h18v-7h13v21H10z"/><path d="M24 31l-4-3M40 31l4-3M25 25l-3-3M39 25l3-3"/>',
  welding: '<path d="M6 44h22v12H6zM36 44h22v12H36z"/><path d="M22 44c3 4 11 4 14 0"/><path d="M8 8l12 12M20 20l10 10"/><path d="M23 34l-4-2M35 34l4-2M29 33v-5"/>',
  sample: '<circle cx="25" cy="25" r="13"/><path d="M34.4 34.4 47 47"/><path d="M19 25l4 4 8-9"/>'
}
// Only services that the client's own materials list; nothing here is a new capability claim.
const services = computed(() => [
  { code: 'laser', name: t('激光切割','Laser cutting') },
  { code: 'grooving', name: t('刨槽加工','Grooving') },
  { code: 'press-brake', name: t('折弯成型','Press brake forming') },
  { code: 'wire', name: t('线切割','Wire cutting') },
  { code: 'welding', name: t('焊接与组装','Welding & assembly') },
  { code: 'sample', name: t('打样制作','Sample making') }
])
</script>
<template>
  <section class="home-services" :aria-labelledby="headingId">
    <div class="home-services-title"><div class="container"><h2 :id="headingId">{{ title[0] }}<span>{{ zh ? '' : ' ' }}{{ title[1] }}</span></h2></div></div>
    <div class="container">
      <ul class="home-services-grid">
        <li v-for="item in services" :key="item.code" class="home-services-item">
          <svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" v-html="icons[item.code]"/>
          <h3>{{ item.name }}</h3>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.home-services{background:linear-gradient(180deg,#f0f3f3 0%,#f8f9f9 55%,#fff 100%)}
.home-services-title{padding-top:56px;padding-bottom:26px;margin-bottom:48px;border-bottom:1px solid var(--line)}
.home-services-title h2{text-align:center;font-size:clamp(1.6rem,2.3vw,2rem);font-weight:700;letter-spacing:-.03em}
.home-services-title h2 span{color:var(--red)}
/* Tracks match the icon width so space-between distributes the visible gaps evenly. */
.home-services-grid{display:grid;grid-template-columns:repeat(6,min(8.333%,104px));justify-content:space-between;row-gap:36px;margin:0;padding:0 0 64px;list-style:none}
.home-services-item{min-width:0;text-align:center}
.home-services-item svg{display:block;width:100%;height:auto;color:var(--ink)}
.home-services-item h3{margin-top:14px;font-size:1.1rem;line-height:1.4;font-weight:650;letter-spacing:-.02em;text-wrap:balance;overflow-wrap:anywhere}
@media(min-width:801px){
.home-services-item:first-child{text-align:left}
.home-services-item:last-child{text-align:right}
}
@media(max-width:800px){
.home-services-grid{grid-template-columns:repeat(3,min(14.667%,96px))}
.home-services-item:nth-child(3n + 1){text-align:left}
.home-services-item:nth-child(3n){text-align:right}
}
@media(max-width:600px){
.home-services-title{padding-top:40px;padding-bottom:20px;margin-bottom:32px}
.home-services-grid{grid-template-columns:repeat(3,min(18.667%,72px));row-gap:28px;padding-bottom:48px}
.home-services-item h3{margin-top:10px;font-size:.92rem}
}
</style>
