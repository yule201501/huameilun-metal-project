import messages from '~/locales/messages.json'
import { defaultLocale, localePrefix, siteLanguages, localizedPath } from '~/utils/locales'
const dictionaries = messages as Record<string, Record<string, string>>
export function useLocale() {
  const route = useRouter().currentRoute
  // Without a language prefix the route carries no locale segment, so the default language applies.
  const locale = computed(() => String(route.value.params.locale || defaultLocale))
  const zh = computed(() => locale.value.startsWith('zh-'))
  const t = (cn: string, en: string) => locale.value === 'zh-CN' ? cn : locale.value === 'en' ? en : (dictionaries[locale.value]?.[en] ?? en)
  // Without a prefix the home link is "/" rather than an empty path, which would resolve to the current page.
  const link = (path = '') => localePrefix ? `/${locale.value}${path}` : (path || '/')
  // Dates are stored as ISO text. Russian pages show day.month.year, the other editions keep the ISO form.
  const formatDate = (iso: string) => {
    const text = String(iso || '').slice(0, 10)
    const [year, month, day] = text.split('-')
    return locale.value === 'ru' && year && month && day ? `${day}.${month}.${year}` : text
  }
  return { locale, zh, t, link, formatDate, languages: siteLanguages, localizedPath }
}
