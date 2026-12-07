<script setup lang="ts">
import { processingIcons, processingLabels } from '~/utils/processing'
const { zh, t } = useLocale()
// Pages that show this band pass their own id so each heading stays unique within the page.
withDefaults(defineProps<{ headingId?: string, sideTitle?: boolean }>(), { headingId: 'processing-band-heading' })
// Two-tone title like the reference: neutral first half, accent second half.
const title = computed(() => [t('加工','What we'), t('项目','fabricate')])
// Chinese labels with a slash break after the slash instead of splitting a word mid-way.
const lines = (name: string) => zh.value ? name.replace('/', '/<br>') : name
const items = computed(() => processingLabels.map(([code, cn, en]) => ({ code, name: t(cn, en) })))
</script>
<template>
  <section class="processing-band" :class="{ 'processing-band-side-title': sideTitle }" :aria-labelledby="headingId">
    <div class="processing-band-title"><div class="container"><h2 :id="headingId">{{ title[0] }}<span>{{ zh ? '' : ' ' }}{{ title[1] }}</span></h2></div></div>
    <div class="container">
      <ul class="processing-band-grid">
        <li v-for="item in items" :key="item.code" class="processing-band-item">
          <span class="processing-band-icon" aria-hidden="true"><svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" v-html="processingIcons[item.code]"/></span>
          <h3 v-html="lines(item.name)"/>
        </li>
      </ul>
    </div>
  </section>
</template>

<style scoped>
/* --d is the side of the rotated square; its diagonal is what the eye reads as the diamond's size. */
.processing-band{--d:104px;background:var(--dark);color:#fff;padding:44px 0 48px}
.processing-band-title{padding-bottom:20px;margin-bottom:calc(var(--d)*.207 + 24px);border-bottom:1px solid #ffffff29}
.processing-band-title h2{text-align:center;font-size:clamp(1.6rem,2.3vw,2rem);font-weight:700;letter-spacing:-.03em}
.processing-band-side-title .processing-band-title {
  padding: 0;
  margin: 0;
  border: 0;
}
.processing-band-side-title .processing-band-title h2 {
  text-align: left;
  font-size: clamp(1.45rem, 2.2vw, 2rem);
  overflow-wrap: anywhere;
}
@media (min-width: 801px) {
  .processing-band-side-title {
    display: grid;
    grid-template-columns: fit-content(12rem) minmax(0, 1fr);
    align-items: start;
    gap: clamp(12px, 2vw, 24px);
    padding-inline: max(40px, calc((100% - 1240px) / 2));
  }
  .processing-band-side-title .container { width: 100%; margin: 0; }
}
@media (max-width: 800px) {
  .processing-band-side-title .processing-band-title { margin-bottom: 24px; }
}
/* The accent half is the brand red lightened, because the red itself does not read on the dark ground. */
.processing-band-title h2 span{color:#f39893}
/* Four per row at every width, so the eight items always form two rows. */
.processing-band-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:32px 24px;margin:0;padding:0;list-style:none}
/* --w is the icon box, capped at 68% of the cell so neighbouring diamonds never touch on narrow screens.
   The rotated square overhangs the box by 0.207 x --w on each side; the margins keep that space clear. */
.processing-band-item{--w:min(var(--d),68%);min-width:0;text-align:center}
.processing-band-icon{position:relative;display:grid;place-items:center;width:var(--w);aspect-ratio:1;margin:calc(var(--w)*.207) auto 0}
.processing-band-icon::before{content:'';position:absolute;inset:0;transform:rotate(45deg);border-radius:5%;background:var(--red);box-shadow:0 16px 26px -10px rgba(0,0,0,.65)}
.processing-band-icon svg{position:relative;width:56%;height:56%;color:#fff}
.processing-band-item h3{margin:calc(var(--w)*.207 + 14px) 0 0;font-size:1.15rem;line-height:1.4;font-weight:650;letter-spacing:-.02em;text-wrap:balance;overflow-wrap:anywhere}
@media(max-width:1000px){
.processing-band{--d:80px;padding:40px 0 44px}
.processing-band-title{padding-bottom:18px}
.processing-band-grid{gap:28px 16px}
.processing-band-item h3{font-size:1rem}
}
@media(max-width:600px){
.processing-band{--d:56px;padding:32px 0 40px}
.processing-band-title{padding-bottom:14px}
.processing-band-grid{gap:24px 8px}
.processing-band-item h3{font-size:.82rem}
}
</style>
