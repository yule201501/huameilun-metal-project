<script setup lang="ts">
import { defaultLocale, localeCodes, localePrefix } from '~/utils/locales'
defineProps<{ error: { statusCode: number; statusMessage?: string } }>()
const { t, locale } = useLocale()
// Only a multilingual site keeps the language in the home path.
const home = computed(() => localePrefix ? '/' + (localeCodes.includes(locale.value) ? locale.value : defaultLocale) : '/')
</script>
<template><main class="container section narrow"><p class="eyebrow">HUAMEILUN</p><h1>{{ error.statusCode === 404 ? t('页面未找到','Page not found') : t('服务暂不可用','Temporarily unavailable') }}</h1><button class="button" @click="clearError({ redirect: home })">{{ t('返回首页','Back to home') }}</button></main></template>
