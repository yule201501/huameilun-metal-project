<script setup lang="ts">
import type { Content } from '~/types/content'
import { productImages } from '~/utils/productImages'
const props = defineProps<{ item: Content }>()
const { t } = useLocale()
const images = computed(() => productImages(props.item))
const selected = ref(0)
const current = computed(() => images.value[selected.value] || images.value[0])
watch(() => [props.item.id, ...images.value.map(image => image.url)], () => { selected.value = 0 })
function move(step: number) { if (images.value.length > 1) selected.value = (selected.value + step + images.value.length) % images.value.length }
let touch: { x: number; y: number } | null = null
function startTouch(event: TouchEvent) { const point = event.touches[0]; touch = point ? { x: point.clientX, y: point.clientY } : null }
function endTouch(event: TouchEvent) {
  const point = event.changedTouches[0]
  if (touch && point) { const dx = point.clientX - touch.x; const dy = point.clientY - touch.y; if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) move(dx < 0 ? 1 : -1) }
  touch = null
}
</script>
<template><div class="product-gallery">
  <figure v-if="current">
    <div class="gallery-main" role="group" :aria-label="t('产品图片，左右方向键切换','Product images; use left and right arrow keys')" :tabindex="images.length > 1 ? 0 : undefined" @keydown.left.prevent="move(-1)" @keydown.right.prevent="move(1)" @touchstart.passive="startTouch" @touchend.passive="endTouch" @touchcancel="touch=null">
      <img :src="current.url" :alt="current.caption || item.title" decoding="async"/>
      <template v-if="images.length > 1"><button class="gallery-arrow previous" type="button" :aria-label="t('上一张图片','Previous image')" @click="move(-1)">‹</button><button class="gallery-arrow next" type="button" :aria-label="t('下一张图片','Next image')" @click="move(1)">›</button><span class="gallery-count" aria-live="polite" aria-atomic="true">{{ selected + 1 }} / {{ images.length }}</span></template>
    </div>
    <figcaption v-if="item.kind !== 'product'"><ImageAttribution :image="current"/></figcaption>
  </figure>
  <ProductArt v-else :label="t('系列示意 · 实拍待补充','Collection illustration · photos to follow')"/>
  <div v-if="images.length > 1" class="gallery-thumbnails" role="group" :aria-label="t('选择产品图片','Choose a product image')"><button v-for="(image,index) in images" :key="image.url" type="button" :aria-label="t('图片 ','Image ') + (index + 1) + ': ' + image.caption" :aria-pressed="selected === index" :class="{ active: selected === index }" @click="selected=index"><img :src="image.url" :alt="image.caption" loading="lazy"/></button></div>
  <p v-if="item.kind !== 'product' && current?.reference" class="reference-note">{{ t('本图来自客户提供的第三方产品手册，仅供造型与应用参考，不代表华美伦实拍或已确认供货型号。','From a third-party catalog supplied by the client, for design and application reference only. This is not a Huameilun product photograph or a confirmed supply model.') }}</p>
</div></template>
<style scoped>
figure{margin:0}.gallery-main{position:relative;aspect-ratio:3/2;background:#f0f2f2;touch-action:pan-y}.gallery-main>img{display:block;width:100%;height:100%;object-fit:contain}.gallery-main:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.gallery-arrow{position:absolute;top:50%;transform:translateY(-50%);width:44px;height:44px;border:1px solid #ffffff90;background:#18272ede;color:#fff;font-size:2rem;line-height:1;border-radius:50%;display:grid;place-items:center}.gallery-arrow:hover{background:var(--red)}.previous{left:12px}.next{right:12px}.gallery-count{position:absolute;right:12px;bottom:12px;border-radius:2px;background:#18272ede;color:#fff;padding:3px 10px;font-size:.8rem}
.gallery-thumbnails{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;margin-top:12px}.gallery-thumbnails button{padding:3px;aspect-ratio:3/2;background:#f5f6f6;border:2px solid transparent;cursor:pointer}.gallery-thumbnails button.active{border-color:var(--red)}.gallery-thumbnails img{width:100%;height:100%;object-fit:contain}.reference-note{font-size:.78rem;line-height:1.7;margin:16px 0 0;color:var(--muted)}.product-gallery{min-width:0}
</style>
