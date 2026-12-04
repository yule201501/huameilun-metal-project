<script setup lang="ts">
import type { ContentImage } from '~/types/content'
defineProps<{ image: ContentImage; compact?: boolean; hideSource?: boolean }>()
const { t } = useLocale()
</script>
<template><div v-if="image.reference || (!compact && image.caption) || (!hideSource && image.source)" class="image-attribution" :class="{ compact }">
  <span v-if="image.reference" class="reference-label">{{ t('产品参考图','Product reference image') }}</span>
  <p v-if="!compact || image.reference">{{ image.caption }}</p>
  <p v-if="image.source && !hideSource" class="source">{{ t('来源：','Source: ') }}{{ image.source }}<span v-if="image.sourcePage"> · {{ t('第 ','p. ') }}{{ image.sourcePage }}{{ t(' 页','') }}</span></p>
</div></template>
<style scoped>
.image-attribution{padding:14px 18px;background:#f3f5f5;border-top:1px solid var(--line);overflow-wrap:anywhere}.reference-label{display:inline-block;font-size:.72rem;font-weight:600;color:#8c3b24;background:#f4e8dc;padding:3px 9px}.image-attribution p{font-size:.83rem;margin:8px 0 0;line-height:1.6}.image-attribution .source{font-size:.72rem;color:var(--muted)}.compact{padding:10px 16px}.compact p{font-size:.74rem}.compact .source{font-size:.68rem}
</style>
