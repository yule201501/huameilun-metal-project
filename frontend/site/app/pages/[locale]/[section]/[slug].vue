<script setup lang="ts">
import type { Content } from '~/types/content'
const { locale, t, link } = useLocale()
const route = useRoute()
const section = String(route.params.section)
const kind = ({ products: 'product', news: 'news', cases: 'case' } as Record<string,string>)[section]
if (!kind) throw createError({ statusCode: 404 })
const { data, error } = await useFetch<Content>(`/api/public/contents/${kind}/${locale.value}/${route.params.slug}`)
if (error.value || !data.value) throw createError({ statusCode: error.value?.statusCode === 404 ? 404 : 503, statusMessage: error.value?.statusCode === 404 ? t('内容不存在或尚未发布','Content not found or not published') : t('内容服务暂不可用','Content service unavailable') })
usePageSeo(data.value.title, data.value.summary, data.value.translations?.map(item => item.locale))
</script>
<template><div v-if="data" class="container section"><nav class="breadcrumb"><NuxtLink :to="link()">{{ t('首页','Home') }}</NuxtLink><span>/</span><NuxtLink :to="link(`/${section}`)">{{ t('返回目录','Back to collection') }}</NuxtLink></nav><article class="detail-grid"><div class="detail-media"><img v-if="data.cover" :src="data.cover" :alt="data.title"/><ProductArt v-else :label="t('系列示意 · 实拍待补充','Collection illustration · photos to follow')"/></div><div><p class="eyebrow">{{ kind === 'product' ? 'HUAMEILUN COLLECTION' : data.publishedAt.slice(0,10) }}</p><h1>{{ data.title }}</h1><p class="lead">{{ data.summary }}</p><div class="prose">{{ data.body }}</div><NuxtLink v-if="kind === 'product'" class="button" :to="{ path: link('/contact'), query: { product: data.title } }">{{ t('咨询此系列','Enquire about this collection') }}</NuxtLink></div></article></div></template>
