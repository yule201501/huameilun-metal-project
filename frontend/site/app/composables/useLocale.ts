import messages from '~/locales/messages.json'
import { defaultLocale, siteLanguages, localizedPath } from '~/utils/locales'
const dictionaries = messages as Record<string, Record<string, string>>
export function useLocale() {
  const route = useRouter().currentRoute
  const locale = computed(() => String(route.value.params.locale || defaultLocale))
  const zh = computed(() => locale.value.startsWith('zh-'))
  const t = (cn: string, en: string) => locale.value === 'zh-CN' ? cn : locale.value === 'en' ? en : (dictionaries[locale.value]?.[en] ?? en)
  const link = (path = '') => `/${locale.value}${path}`
  return { locale, zh, t, link, languages: siteLanguages, localizedPath }
}
