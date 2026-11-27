<script setup lang="ts">
import type { Content } from '~/types/content'
defineProps<{ item: Content; section: string }>()
const { t, link } = useLocale()
</script>
<template><NuxtLink :to="link(`/${section}/${item.slug}`)" class="content-card"><div class="card-media"><img v-if="item.cover" :src="item.cover" :alt="item.title" loading="lazy"/><ProductArt v-else :label="t('系列示意 · 实拍待补充','Collection illustration · photos to follow')" compact/></div><div class="card-body"><span class="eyebrow">{{ item.kind === 'product' ? (item.summary) : item.publishedAt.slice(0,10) }}</span><h3>{{ item.title }}</h3><p>{{ item.kind === 'product' ? t('了解系列与应用，沟通您的项目需求。','Explore the collection and discuss your requirements.') : item.summary }}</p><span class="text-link">{{ t('了解详情','Explore collection') }}</span></div></NuxtLink></template>
