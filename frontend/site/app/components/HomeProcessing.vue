<script setup lang="ts">
import { processingIcons, processingLabels, type ProcessingCode } from '~/utils/processing'
const { zh, t } = useLocale()
// The title keeps the reference layout: neutral first half, accent second half.
const title = computed(() => [t('加工','What we'), t('项目','fabricate')])
// Alternative text and natural pixel size of each cropped photo; the layout never scales a photo above it.
const photos: Record<ProcessingCode, { alt: () => string, size?: [number, number] }> = {
  machinery: { alt: () => t('激光切割','Laser cutting') + t('设备',' equipment') },
  components: { alt: () => t('线切割','Wire cutting') + t('设备',' equipment') },
  'electric-machines': { alt: () => t('刨槽加工','Grooving') + t('设备',' equipment') },
  apparatus: { alt: () => t('华美伦仓位区','HUAMEILUN material storage') },
  telecom: { alt: () => t('线切割','Wire cutting') + t('控制屏幕',' control screen') },
  'food-medical': { alt: () => t('工人在红灰色折弯机前定位金属板材','Worker positioning sheet metal at a red and gray press brake'), size: [413, 826] },
  'electronic-enclosures': { alt: () => t('折弯成型','Press brake forming') + t('设备',' equipment') },
  'bent-enclosures': { alt: () => t('各式金属曲折外壳','Bent metal enclosures') + t('主题配图',' themed image') }
}
const items = computed(() => processingLabels.map(([code, cn, en]) => {
  const photo = photos[code]
  return { code, name: t(cn, en), alt: photo.alt(), size: photo.size || [512, 1024] as [number, number] }
}))
</script>
<template>
  <section class="home-processing" aria-labelledby="home-processing-heading">
    <div class="home-processing-title"><div class="container"><h2 id="home-processing-heading">{{ title[0] }}<span>{{ zh ? '' : ' ' }}{{ title[1] }}</span></h2></div></div>
    <div class="container">
      <ul class="home-processing-grid">
        <li v-for="item in items" :key="item.code" class="home-processing-item">
          <div class="home-processing-figure">
            <div class="home-processing-photo"><img :src="'/media/processing/' + item.code + '.webp'" :alt="item.alt" :width="item.size[0]" :height="item.size[1]" loading="lazy" decoding="async"/>
              <div class="home-processing-diamond" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" v-html="processingIcons[item.code]"/></div>
            </div>
          </div>
          <h3>{{ item.name }}</h3>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
.home-processing{padding:60px 0 76px;background:linear-gradient(180deg,#f0f3f3 0%,#f8f9f9 50%,#fff 100%)}
.home-processing-title{padding-bottom:28px;margin-bottom:56px;border-bottom:1px solid var(--line)}
.home-processing-title h2{text-align:center;font-size:clamp(1.9rem,3vw,2.75rem);font-weight:700;letter-spacing:-.03em}
.home-processing-title h2 span{color:var(--red)}
/* Photo is 1:2 and fills 60% of its cell; the diamond is a square the width of the photo,
   centred on the photo's bottom edge, so it never leaves the cell. Two rows of four. */
.home-processing-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));row-gap:64px;margin:0;padding:0;list-style:none}
.home-processing-item{min-width:0;text-align:center}
.home-processing-figure{position:relative;width:60%;margin-inline:auto}
.home-processing-photo{position:relative;aspect-ratio:1/2;background:#e3e8e8}
.home-processing-photo img{width:100%;height:100%;object-fit:cover;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 22%);mask-image:linear-gradient(180deg,transparent 0,#000 22%)}
.home-processing-diamond{position:absolute;left:50%;top:100%;width:141.4%;aspect-ratio:1;transform:translate(-50%,-50%);display:grid;place-items:center;pointer-events:none}
.home-processing-diamond::before{content:'';position:absolute;inset:14.64%;transform:rotate(45deg);border-radius:5%;background:var(--red);box-shadow:0 18px 32px -10px rgba(163,26,32,.5)}
.home-processing-diamond svg{position:relative;width:46%;height:46%;color:#fff}
/* 42.42% = half the diamond's diagonal (0.707 x 60% of the cell) */
.home-processing-item h3{margin:calc(42.42% + 30px) auto 0;max-width:92%;font-size:1.15rem;line-height:1.4;font-weight:650;letter-spacing:-.02em;text-wrap:balance}
@media(max-width:1000px){
.home-processing{padding:48px 0 60px}
.home-processing-title{padding-bottom:22px;margin-bottom:40px}
.home-processing-grid{row-gap:44px}
.home-processing-item h3{margin-top:calc(42.42% + 24px);font-size:.95rem}
}
/* Phones: two columns, four rows; the photo takes a larger share of the narrower cell. */
@media(max-width:600px){
.home-processing-grid{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:36px}
.home-processing-figure{width:min(64%,150px)}
.home-processing-item h3{margin-top:calc(45.25% + 22px)}
}
</style>
