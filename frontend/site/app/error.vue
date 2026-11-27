<script setup lang="ts">
defineProps<{ error: { statusCode: number; statusMessage?: string } }>()
</script>
<template><main class="container section narrow"><p class="eyebrow">HUAMEILUN</p><h1>{{ error.statusCode === 404 ? '页面未找到 / Page not found' : '服务暂不可用 / Temporarily unavailable' }}</h1><p>{{ error.statusMessage }}</p><button class="button" @click="clearError({ redirect: '/zh-CN' })">返回首页 / Home</button></main></template>
