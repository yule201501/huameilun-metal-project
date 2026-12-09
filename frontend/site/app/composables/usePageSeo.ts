import { defaultLocale, localeCodes, localizedPath, siteLanguages } from '~/utils/locales'
export function usePageSeo(title: string, description: string, languages = localeCodes) {
  const route = useRouter().currentRoute
  const config = useRuntimeConfig()
  useSeoMeta({ title: `${title} | 华美伦 HUAMEILUN`, description, ogTitle: title, ogDescription: description, robots: config.public.indexable ? 'index, follow' : 'noindex, nofollow' })
  useHead(() => ({ htmlAttrs: { lang: String(route.value.params.locale), dir: siteLanguages.find(item => item.code === route.value.params.locale)?.dir === 'rtl' ? 'rtl' as const : 'ltr' as const }, link: [
    { rel: 'canonical', href: config.public.siteUrl + route.value.path },
    ...languages.filter(lang => localeCodes.includes(lang)).map(lang => ({ rel: 'alternate' as const, type: 'text/html', hreflang: lang, href: config.public.siteUrl + localizedPath(route.value.path, lang) })),
    // Search engines send visitors whose language is not listed to the default language.
    { rel: 'alternate' as const, type: 'text/html', hreflang: 'x-default', href: config.public.siteUrl + localizedPath(route.value.path, defaultLocale) }
  ] }))
}
