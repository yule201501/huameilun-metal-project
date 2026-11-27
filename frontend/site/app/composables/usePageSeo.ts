export function usePageSeo(title: string, description: string, languages = ['zh-CN','en']) {
  const route = useRoute()
  const config = useRuntimeConfig()
  useSeoMeta({ title: `${title} | 华美伦 HUAMEILUN`, description, ogTitle: title, ogDescription: description, robots: config.public.indexable ? 'index, follow' : 'noindex, nofollow' })
  useHead({ htmlAttrs: { lang: String(route.params.locale) }, link: [
    { rel: 'canonical', href: config.public.siteUrl + route.path },
    ...languages.map(lang => ({ rel: 'alternate' as const, type: 'text/html', hreflang: lang, href: config.public.siteUrl + route.path.replace(/^\/(zh-CN|en)/, `/${lang}`) }))
  ] })
}
