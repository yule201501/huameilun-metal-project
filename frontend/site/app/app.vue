<script setup lang="ts">
const { locale, t, link, languages, localizedPath } = useLocale()
const route = useRouter().currentRoute
const open = ref(false)
watch(() => route.value.fullPath, () => { open.value = false })
const navigation = computed(() => [[t('首页','Home'),''],[t('产品中心','Products'),'/products'],[t('关于华美伦','About'),'/about'],[t('资讯动态','Insights'),'/news'],[t('技术分享','Technical insights'),'/cases']])
// In English and Chinese the closed selector reads "Language"; the other languages show their own name.
const showsLanguageTitle = computed(() => ['en', 'zh-CN'].includes(locale.value))
async function changeLanguage(event: Event) {
  const target = (event.target as HTMLSelectElement).value
  let path = localizedPath(route.value.path, target)
  const parts = route.value.path.split('/').filter(Boolean)
  const kind = ({ products: 'product', news: 'news', cases: 'case' } as Record<string,string>)[parts[1] || '']
  if (kind && parts[2]) {
    const available = await $fetch(`/api/public/contents/${kind}/${target}/${parts[2]}`).then(() => true).catch(() => false)
    if (!available) path = `/${target}/${parts[1]}`
  }
  await navigateTo({ path, query: route.value.query, hash: route.value.hash })
}
</script>
<template>
  <div>
    <a class="skip-link" href="#main">{{ t('跳转到正文','Skip to content') }}</a>
    <div class="utility"><div class="container">{{ t('精于制造 · 适配为先','Precision in metal. Made to fit.') }}<span>HUAMEILUN · {{ t('钣金制造','SHEET METAL MANUFACTURING') }}</span></div></div>
    <header class="header" @keydown.esc="open = false"><div class="container header-inner">
      <NuxtLink :to="link()" class="brand"><img class="brand-logo" src="/brand/hmlun-logo.svg" alt="HMLUN" width="1600" height="386"></NuxtLink>
      <button class="mobile-toggle" :aria-expanded="open" aria-controls="navigation" @click="open = !open">{{ open ? t('关闭','Close') : t('菜单','Menu') }}</button>
      <nav id="navigation" :class="{ open }" :aria-label="t('主导航','Main navigation')"><NuxtLink v-for="[name,path] in navigation" :key="path" :to="link(path)">{{ name }}</NuxtLink></nav>
      <!-- The language selector only appears while the site offers more than one language. -->
      <div class="header-actions"><span v-if="languages.length > 1" class="language-select-wrap"><select class="language-select" :class="{ 'shows-title': showsLanguageTitle }" :aria-label="t('语言','Language')" @change="changeLanguage"><option v-for="language in languages" :key="language.code" :value="language.code" :selected="language.code === locale" :lang="language.code">{{ language.label }}</option></select><span v-if="showsLanguageTitle" class="language-select-title" aria-hidden="true">Language</span></span><NuxtLink class="button small" :to="link('/contact')">{{ t('项目询盘','Enquire') }}</NuxtLink></div>
    </div></header>
    <main id="main"><NuxtPage :page-key="pageRoute => pageRoute.path" /></main>
    <footer><div class="container footer-grid"><div><NuxtLink class="footer-brand" :to="link()"><img class="brand-logo" src="/brand/hmlun-logo.svg" alt="HMLUN" width="1600" height="386" loading="lazy"></NuxtLink><p>{{ t('专注家用与商用钣金制造。','Sheet metal manufacturing for residential and commercial applications.') }}</p><p>{{ t('精于制造，品质同源，适配为先，诚信共赢。','Precision manufacturing. Consistent quality. Practical fit. Honest partnerships.') }}</p></div><div><h3>{{ t('探索华美伦','Explore') }}</h3><NuxtLink :to="link('/products')">{{ t('产品中心','Products') }}</NuxtLink><NuxtLink :to="link('/about')">{{ t('关于我们','About us') }}</NuxtLink><NuxtLink :to="link('/cases')">{{ t('技术分享','Technical insights') }}</NuxtLink></div><div><h3>{{ t('开始合作','Start a conversation') }}</h3><p>{{ t('告诉我们您的应用场景与加工需求。','Tell us about your application and manufacturing requirements.') }}</p><CompanyContacts compact/><NuxtLink :to="link('/contact')">{{ t('提交项目需求','Submit your enquiry') }}</NuxtLink></div></div><div class="container footer-bottom"><span>© {{ new Date().getFullYear() }} HUAMEILUN</span><NuxtLink :to="link('/privacy')">{{ t('隐私说明','Privacy notice') }}</NuxtLink></div></footer>
  </div>
</template>
