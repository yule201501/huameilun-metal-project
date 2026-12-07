export default defineEventHandler(event => {
  const config = useRuntimeConfig(event)
  setHeader(event, 'Content-Type', 'text/plain; charset=utf-8')
  return config.public.indexable ? `User-agent: *\nDisallow: /admin/\nDisallow: /api/\nDisallow: /prod-api/\nSitemap: ${config.public.siteUrl}/sitemap.xml\n` : 'User-agent: *\nDisallow: /\n'
})
