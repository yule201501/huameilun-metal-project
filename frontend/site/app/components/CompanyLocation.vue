<script setup lang="ts">
import { companyContact } from '~/utils/companyContact'
const { locale, zh, t } = useLocale()
const address = computed(() => t(companyContact.addressZh, companyContact.addressEn))
// "latitude,longitude". Google draws mainland China in Amap's own coordinate system, so the pair is passed as it is.
const query = encodeURIComponent(companyContact.googleMapsLocation || companyContact.addressZh)
const mapUrl = computed(() => `https://www.google.com/maps?q=${query}&hl=${encodeURIComponent(locale.value)}&z=17&output=embed`)
const openUrl = `https://www.google.com/maps/search/?api=1&query=${query}`
const directionsUrl = `https://www.google.com/maps/dir/?api=1&destination=${query}`
// Amap lists longitude first.
const amapUrl = computed(() => companyContact.amapLocation ? `https://uri.amap.com/marker?position=${companyContact.amapLocation}&name=${encodeURIComponent(zh.value ? '华美伦' : 'HUAMEILUN')}&coordinate=gaode&callnative=1` : '')
const mapState = ref<'loading' | 'ready' | 'failed'>('loading')
// The map frame is cross-origin and reports a failed load exactly like a successful one, so whether
// Google can be reached is judged by a separate request to its connectivity-check address instead.
onMounted(() => {
  if (!companyContact.googleMapsLocation) return
  let timer = 0
  const settle = (state: 'ready' | 'failed') => {
    clearTimeout(timer)
    mapState.value = state
  }
  // A slow answer is not a failure: the note appears after 15 s and is withdrawn if Google answers later.
  timer = window.setTimeout(() => settle('failed'), 15000)
  // A rejected request is retried twice so that one dropped connection does not hide a working map.
  const probe = (attempt: number) => fetch('https://www.google.com/generate_204', { mode: 'no-cors', cache: 'no-store' })
    .then(() => settle('ready'), () => {
      if (attempt < 2) setTimeout(() => probe(attempt + 1), 600)
      else settle('failed')
    })
  probe(0)
})
</script>

<template>
  <section class="company-location" aria-labelledby="company-location-heading">
    <h2 id="company-location-heading">{{ t('工厂地址', 'Factory address') }}</h2>
    <template v-if="companyContact.googleMapsLocation">
      <iframe v-show="mapState !== 'failed'" class="company-map" :src="mapUrl" :title="t('工厂地址', 'Factory address') + ' — Google Maps'" width="560" height="280" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen />
      <div v-if="mapState === 'failed'" class="map-note" role="status"><svg viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M24 43S9 29 9 19a15 15 0 0 1 30 0c0 10-15 24-15 24Z"/><circle cx="24" cy="19" r="5"/></svg><p>{{ t('地图暂时无法加载，当前网络可能无法访问谷歌地图。','The map could not be loaded. Google Maps may be unreachable on your network.') }}</p></div>
    </template>
    <div v-else class="map-note"><svg viewBox="0 0 48 48" width="42" height="42" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M24 43S9 29 9 19a15 15 0 0 1 30 0c0 10-15 24-15 24Z"/><circle cx="24" cy="19" r="5"/></svg><p>{{ t('地图位置待确认', 'Map location awaiting confirmation') }}</p></div>
    <address>{{ address }}</address>
    <div class="map-links">
      <a class="map-link" :href="openUrl" target="_blank" rel="noopener noreferrer">{{ t('在谷歌地图中打开', 'Open in Google Maps') }} <span aria-hidden="true">↗</span></a>
      <a class="map-link" :href="directionsUrl" target="_blank" rel="noopener noreferrer">{{ t('路线导航', 'Get directions') }} <span aria-hidden="true">↗</span></a>
      <a v-if="mapState === 'failed' && amapUrl" class="map-link" :href="amapUrl" target="_blank" rel="noopener noreferrer">{{ t('在高德地图中打开', 'Open in Amap') }} <span aria-hidden="true">↗</span></a>
    </div>
  </section>
</template>

<style scoped>
.company-location{margin-top:28px;min-width:0}
.company-location h2{margin:0 0 16px}
.company-map{display:block;width:100%;height:280px;border:1px solid var(--line);border-radius:2px;background:var(--paper)}
.map-note{height:280px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;padding:0 20px;text-align:center;background:var(--paper);border:1px solid var(--line);color:var(--muted)}
.map-note p{margin:0;font-size:.9rem;line-height:1.6}
.company-location address{margin-top:14px;font-style:normal;font-size:.94rem;line-height:1.8;color:var(--muted);overflow-wrap:anywhere}
.map-links{display:flex;flex-wrap:wrap;gap:4px 22px;margin-top:8px}
.map-link{display:inline-flex;gap:6px;align-items:center;min-height:32px;color:var(--red);font-size:.88rem;text-decoration:underline;text-underline-offset:4px}
@media(max-width:600px){.company-map,.map-note{height:260px}}
</style>
