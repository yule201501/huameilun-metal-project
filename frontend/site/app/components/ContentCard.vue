<script setup lang="ts">
import type { Content } from '~/types/content'
import { productImages } from '~/utils/productImages'
const props = defineProps<{ item: Content; section: string }>()
const images = computed(() => productImages(props.item))
const selected = ref(0)
const current = computed(() => images.value[selected.value])
const multiple = computed(() => props.item.kind === 'product' && images.value.length > 1)
watch(() => [props.item.id, ...images.value.map(image => image.url)], () => { selected.value = 0 })
function move(step: number) { selected.value = (selected.value + step + images.value.length) % images.value.length }
const { t, link, formatDate } = useLocale()
const detailLink = computed(() => link(`/${props.section}/${props.item.slug}`))
</script>
<template><article class="content-card">
  <div>
    <div class="card-media">
      <NuxtLink :to="detailLink" class="card-image-link" :aria-label="item.title"><img v-if="current" :src="current.url" :alt="current.caption || item.title" loading="lazy"/><ProductArt v-else :label="t('系列示意 · 实拍待补充','Collection illustration · photos to follow')" compact/></NuxtLink>
      <div v-if="multiple" class="card-gallery-controls"><button type="button" :aria-label="t('上一张图片：','Previous image: ') + item.title" @click="move(-1)">‹</button><span aria-live="polite" aria-atomic="true">{{ selected + 1 }} / {{ images.length }}</span><button type="button" :aria-label="t('下一张图片：','Next image: ') + item.title" @click="move(1)">›</button></div>
    </div>
    <ImageAttribution v-if="current && item.kind !== 'product'" :image="current" compact/>
  </div>
  <NuxtLink :to="detailLink" class="card-body"><span class="eyebrow">{{ item.kind === 'product' ? item.summary : formatDate(item.publishedAt) }}</span><h3>{{ item.title }}</h3><p>{{ item.kind === 'product' ? t('了解系列与应用，沟通您的项目需求。','Explore the collection and discuss your requirements.') : item.summary }}</p><span class="text-link">{{ t('了解详情','Explore collection') }}</span></NuxtLink>
</article></template>
<style scoped>
.card-media{position:relative}.card-image-link{display:block;width:100%;height:100%}.card-image-link img{width:100%;height:100%;object-fit:contain}.card-body{display:block}.card-gallery-controls{position:absolute;bottom:10px;right:10px;display:flex;align-items:center;background:#18272ee6;color:white;border-radius:3px;overflow:hidden}.card-gallery-controls button{width:44px;height:44px;background:transparent;border:0;color:white;font-size:1.6rem;line-height:1}.card-gallery-controls button:hover{background:var(--red)}.card-gallery-controls button:focus-visible{outline-offset:-4px}.card-gallery-controls span{min-width:42px;text-align:center;font-size:.75rem;font-variant-numeric:tabular-nums}
</style>
