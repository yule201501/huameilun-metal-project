<script setup lang="ts">
defineProps<{ label?: string; compact?: boolean }>()
</script>
<template>
  <div class="product-art" :class="{ compact }" role="img" :aria-label="label || 'Sheet metal illustration'">
    <svg viewBox="0 0 600 400" aria-hidden="true"><defs><linearGradient id="metal" x2="1" y2="1"><stop stop-color="#d8dfe1"/><stop offset=".5" stop-color="#f1f4f5"/><stop offset="1" stop-color="#a3b0b7"/></linearGradient></defs><path d="M108 288 304 354 514 245 320 188Z" fill="#10242b" opacity=".09"/><path d="m136 119 170-73 168 75-167 82Z" fill="#e9eeef"/><path d="m136 119 171 84v133l-171-76Z" fill="url(#metal)"/><path d="m307 203 167-82v134l-167 81Z" fill="#85949c"/><path d="m156 149 128 62v99l-128-58Z" fill="none" stroke="#6c7d85" stroke-width="2"/><path d="m220 180 1 101m97-62 142-70m-142 110 142-69m-142 108 142-69" stroke="#596e78" stroke-width="2"/><path d="m260 229 11 5m60-2 28-14m-28 52 28-14m-28 52 28-14" stroke="#dce6e9" stroke-width="4"/><path d="m136 260 0 25 13 6 0-25m158 70v24l13-7v-23m154-75v24l-13 7v-24" fill="#53656f"/><path d="M115 327h-37m19-19v38m399-260h37m-19-19v38" stroke="#b8262d" opacity=".4"/></svg>
    <span>{{ label }}</span>
  </div>
</template>
