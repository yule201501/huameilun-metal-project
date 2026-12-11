import { defaultLocale, localeCodes, localePrefix, localizedPath, siteLanguages } from '~/utils/locales'
export function usePageSeo(title: string, description: string, languages = localeCodes) {
  const route = useRouter().currentRoute
  const config = useRuntimeConfig()
  useSeoMeta({ title: `${title} | HUAMEILUN`, description, ogTitle: title, ogDescription: description, robots: config.public.indexable ? 'index, follow' : 'noindex, nofollow' })
  useHead(() => {
    // Paths carry a locale segment only while the site has several languages.
    const locale = String(route.value.params.locale || defaultLocale)
    return { htmlAttrs: { lang: locale, dir: siteLanguages.find(item => item.code === locale)?.dir === 'rtl' ? 'rtl' as const : 'ltr' as const }, link: [
      { rel: 'canonical', href: config.public.siteUrl + route.value.path },
      ...((localePrefix ? languages : []).filter(lang => localeCodes.includes(lang)).map(lang => ({ rel: 'alternate' as const, type: 'text/html', hreflang: lang, href: config.public.siteUrl + localizedPath(route.value.path, lang) }))),
      // Alternate-language links exist only while the site has several languages; x-default then receives
      // visitors whose language is not listed. A single-language site has no alternates: canonical and the lang attribute suffice.
      ...(localePrefix ? [{ rel: 'alternate' as const, type: 'text/html' as const, hreflang: 'x-default', href: config.public.siteUrl + localizedPath(route.value.path, defaultLocale) }] : [])
    ] }
  })
}
