<script setup lang="ts">
import type { Category, ContentList } from '~/types/content'
const { locale, t, link } = useLocale()
const route = useRoute()
const section = String(route.params.section)
const kind = ({ products: 'product', news: 'news', cases: 'case' } as Record<string,string>)[section]
if (!kind) throw createError({ statusCode: 404 })
const title = section === 'products' ? t('产品中心','Product collections') : section === 'news' ? t('资讯动态','Insights & updates') : t('技术分享','Technical insights')
usePageSeo(title, section === 'cases' ? t('分享钣金材料、加工工艺与结构应用知识。','Practical insights into sheet metal materials, fabrication and structural applications.') : t('了解华美伦的产品与制造动态。','Explore products and manufacturing updates from HUAMEILUN.'))
const { data: categories } = await useFetch<Category[]>('/api/public/categories')
const searchInput = ref(String(route.query.search || ''))
const page = computed(() => Math.max(1, Number(route.query.page) || 1))
const category = computed(() => String(route.query.category || ''))
const family = computed(() => String(route.query.family || ''))
const query = computed(() => ({ kind, locale: locale.value, category: category.value, family: family.value, search: String(route.query.search || ''), page: page.value }))
const { data, error, status, refresh } = await useFetch<ContentList>('/api/public/contents', { query })
const shown = computed(() => data.value?.rows || [])
function filter(values: Record<string,string|undefined>) { return navigateTo({ path: route.path, query: { ...route.query, page: undefined, ...values } }) }
</script>
<template>
  <section class="page-intro"><div class="container"><p class="eyebrow">HUAMEILUN / {{ section === 'cases' ? t('技术分享','TECHNICAL INSIGHTS') : section === 'products' ? t('产品中心','PRODUCTS') : t('资讯动态','NEWS') }}</p><h1>{{ title }}</h1><p>{{ section === 'products' ? t('家用与商用钣金产品。型号、材质及尺寸可随项目需求进一步沟通。','Residential and commercial sheet metal products. Discuss models, materials and dimensions for your project.') : section === 'cases' ? t('分享钣金材料、加工工艺与结构应用知识，让产品沟通更有依据。','Explore sheet metal materials, fabrication methods and structural applications to inform your next project.') : t('更多内容将随项目进展陆续更新。','More stories will be added as projects develop.') }}</p></div></section>
  <!-- Temporarily hidden at customer request; restore this component to show the processing band.
  <ProcessingBand v-if="section === 'products'" heading-id="products-processing-heading" side-title/>
  -->
  <section class="container section listing-layout" :class="{ 'no-sidebar': section !== 'products' }">
    <aside v-if="section === 'products'" class="category-nav"><h2>{{ t('产品系列','Collections') }}</h2><NuxtLink :to="link('/products')" :class="{ selected: !category && !family }">{{ t('全部产品','All products') }}</NuxtLink><div v-for="group in ['home','commercial']" :key="group"><h3>{{ group === 'home' ? t('家用系列','Residential') : t('商用系列','Commercial') }}</h3><NuxtLink v-for="c in categories?.filter(c => c.family === group)" :key="c.code" :class="{ selected: category === c.code }" :to="{ path: route.path, query: { category: c.code } }">{{ t(c.nameZh,c.nameEn) }}</NuxtLink></div></aside>
    <div><form class="search-bar" @submit.prevent="filter({ search: searchInput || undefined })"><label class="sr-only" for="search">{{ t('搜索内容','Search content') }}</label><input id="search" v-model="searchInput" :placeholder="t('输入关键词搜索','Search by keyword')" maxlength="100"/><button class="button dark" type="submit">{{ t('搜索','Search') }}</button></form>
      <div v-if="error" class="empty" role="alert"><h2>{{ t('内容暂时无法加载','Content is temporarily unavailable') }}</h2><p>{{ t('请稍后重试。','Please try again shortly.') }}</p><button class="button dark" @click="refresh()">{{ t('重新加载','Try again') }}</button></div>
      <p v-else-if="status === 'pending'" role="status">{{ t('正在加载…','Loading…') }}</p>
      <template v-else><p class="results-meta">{{ t('当前显示','Showing') }} {{ shown.length }} {{ t('条内容','entries') }}</p><div v-if="shown.length" class="content-grid" :class="{ 'article-list': section !== 'products' }"><ContentCard v-for="item in shown" :key="item.id" :item="item" :section="section"/></div><div v-else class="empty"><h2>{{ t('暂无相关内容','No content yet') }}</h2><p>{{ t('可以尝试其他分类，或直接告诉我们您的需求。','Try another collection, or tell us what you need.') }}</p><NuxtLink class="button dark" :to="link('/contact')">{{ t('沟通需求','Contact us') }}</NuxtLink></div><nav v-if="data && data.total > 12" class="pagination" :aria-label="t('分页','Pagination')"><button :disabled="page <= 1" @click="navigateTo({ query: { ...route.query, page: page - 1 } })">{{ t('上一页','Previous') }}</button><span>{{ page }} / {{ Math.ceil(data.total / 12) }}</span><button :disabled="page * 12 >= data.total" @click="navigateTo({ query: { ...route.query, page: page + 1 } })">{{ t('下一页','Next') }}</button></nav></template>
    </div>
  </section>
</template>
