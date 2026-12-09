<script setup lang="ts">
const { t } = useLocale()
// Vector redraws of the six icons supplied by the customer, in the supplied order.
const icons: Record<string, string> = {
  laser: `<path d="M22 10h84v7a9 9 0 0 1-9 9H31a9 9 0 0 1-9-9zM49 26v27l5 12h21l5-12V26M49 51h31M54 65v10h20V65M64 75v12M39 26v15M39 48v3M39 59q0 12 15 12M59 26v10M69 26v10"/><path d="M40 97h44a11 11 0 0 1 0 22H40a11 11 0 0 1 0-22M62 97a11 11 0 0 0 0 22"/><circle cx="84" cy="108" r="11"/><path d="M6 119h116v10H6z"/>`,
  punch: `<path d="M36 10h56l-4 10q-2 6-9 6H49q-7 0-9-6zM55 26l-3 11h24l-3-11M54 10v5M64 10v5M74 10v5"/><path d="M54 47l-8 22M64 47v22M74 47l8 22" stroke-dasharray="3 7"/><rect x="41" y="76" width="46" height="20" rx="10"/><circle cx="77" cy="86" r="10"/><rect x="6" y="96" width="116" height="32" rx="16"/><circle cx="21" cy="112" r="5"/><circle cx="107" cy="112" r="5"/><path d="M34 107h60M34 117h60" stroke-dasharray="3 7"/>`,
  brake: `<path d="M16 10h96v43H16zM47 53l5 11h24l5-11M59 64v20l5 3 5-3V64M26 41h25"/><path d="M26 21h24M26 31h25" stroke-dasharray="3 7"/><circle cx="92" cy="33" r="10"/><path d="M92 23v10M33 69l2 2M41 76l4 4M82 78l4-4M91 71l3-3M16 80l48 17 48-17 4 10-52 18-52-18zM49 103v16M79 103v16M8 119h112v10H8zM11 119v-12h9v12M108 119v-12h9v12"/>`,
  metal: `<path d="M16 10h96v30a11 11 0 0 1-11 11H27a11 11 0 0 1-11-11zM49 51l5 13h21l5-13M59 64v37a8 8 0 0 0 16 0V64M59 75l16 9M59 91l16 9M23 119V98h19v8h18M75 106h10V94h19v25M6 119h116v10H6zM26 19v5M26 29v13M36 19v5M36 31v4"/><circle cx="51" cy="25" r="5"/><rect x="69" y="20" width="33" height="21" rx="5"/><path d="M69 30h33M36 65l3 3M44 74l3 3M26 79l4 2M37 86l3 2M94 60l-4 4M86 73l-2 2M105 73l-4 2M94 82l-3 2"/>`,
  sample: `<path d="M8 74l41-41h31L49 74zM8 74h41v42H8zM18 85h21v21H18zM18 106l21-21M49 74v42l19-19M59 98h30v31H59zM59 98l37-37h29L89 98M89 129l36-38V61"/><path d="M24 38 51 12a10 10 0 0 1 14 14L38 53a10 10 0 0 1-14-15z" fill="white"/><circle cx="31" cy="45" r="10" fill="white"/><path d="M61 46 89 18a20 20 0 0 1 28 28L89 74a20 20 0 0 1-28-28z" fill="white"/><circle cx="75" cy="60" r="20" fill="white"/><circle cx="75" cy="60" r="8"/><path d="M103 42l15-15M97 48l-2 2"/>`,
  operator: `<path d="M45 10h38a12 12 0 0 1 12 12v42a28 28 0 0 1-56 0V22a12 12 0 0 1 12-12zM39 32h-5a5 5 0 0 0-5 5v5a5 5 0 0 0 5 5h5M95 32h5a5 5 0 0 1 5 5v5a5 5 0 0 1-5 5h-5"/><rect x="49" y="29" width="36" height="15" rx="1"/><path d="M56 44l12-15M69 44l12-15M57 20h2M66 20h2M75 20h2M57 54h2M66 54h2M75 54h2M60 74h15M65 86v10M39 70l-12 3Q8 80 8 99v30h112V99q0-19-19-26l-6-2M27 74v55M37 76v53M97 76v53M107 78v51M45 83v23h40V83M18 129v-20H8M110 129v-20h10M8 99h5M115 99h5M37 129v-10h18v10M77 129v-10h18v10"/>`
}
const services = computed(() => [
  { code: 'laser', name: t('镭射切割', 'Laser cutting') },
  { code: 'punch', name: t('电脑冲床', 'CNC punching') },
  { code: 'brake', name: t('折床加工', 'Press brake processing') },
  { code: 'metal', name: t('钣金加工', 'Sheet metal fabrication') },
  { code: 'sample', name: t('样品制作', 'Sample production') },
  { code: 'operator', name: t('冲床加工', 'Punch press processing') }
])
</script>

<template>
  <section class="service-icons" :aria-label="t('加工能力', 'Manufacturing capabilities')">
    <ul class="container service-icons-grid">
      <li v-for="item in services" :key="item.code">
        <svg viewBox="0 0 136 140" fill="none" stroke="currentColor" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" v-html="icons[item.code]" />
        <h3>{{ item.name }}</h3>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.service-icons{padding:48px 0 56px;background:#fff;color:var(--ink)}
.service-icons-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:32px;padding:0;list-style:none}
.service-icons-grid li{min-width:0;text-align:center}
.service-icons-grid svg{display:block;width:128px;max-width:100%;height:auto;margin:0 auto}
.service-icons-grid h3{margin-top:20px;font-size:1.1rem;font-weight:650;line-height:1.5;letter-spacing:0;overflow-wrap:anywhere;text-wrap:balance}
@media(max-width:900px){.service-icons-grid{grid-template-columns:repeat(3,minmax(0,1fr));gap:32px 20px}}
@media(max-width:600px){.service-icons{padding:32px 0 40px}.service-icons-grid{gap:28px 16px}.service-icons-grid svg{width:88px}.service-icons-grid h3{margin-top:12px;font-size:.95rem}}
</style>
