export function useLocale() {
  const route = useRouter().currentRoute
  const locale = computed(() => String(route.value.params.locale || 'zh-CN'))
  const zh = computed(() => locale.value === 'zh-CN')
  const t = (cn: string, en: string) => zh.value ? cn : en
  const link = (path = '') => `/${locale.value}${path}`
  return { locale, zh, t, link }
}
