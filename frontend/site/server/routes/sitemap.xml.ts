import languages from '../../../shared/locales.json'
export default defineEventHandler(async event => {
  const config = useRuntimeConfig(event)
  const urls: string[] = []
  for (const { code: locale } of languages) {
    for (const page of ['', '/products','/about','/news','/cases','/contact','/privacy']) urls.push(`/${locale}${page}`)
    for (const [kind,section] of [['product','products'],['news','news'],['case','cases']]) {
      let page = 1, total = 0
      do {
        const res = await $fetch<any>(`${config.apiBase}/public/contents`, { query: { kind, locale, page }, timeout: 10000 }).catch(() => null)
        if (!res || res.code !== 200) throw createError({ statusCode: 503, statusMessage: 'Content service unavailable' })
        total = res.data.total
        for (const item of res.data.rows) urls.push(`/${locale}/${section}/${item.slug}`)
      } while (page++ * 12 < total)
    }
  }
  const escape = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;')
  setHeader(event, 'Content-Type', 'application/xml; charset=utf-8')
  return `<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.map(path => `<url><loc>${escape(config.public.siteUrl + path)}</loc></url>`).join('')}</urlset>`
})
