import languages from '../../../shared/locales.json'
const allowed = new RegExp(`^(public/categories|public/contents(?:/(product|news|case)/(${languages.map(item => item.code).join('|')})/[a-z0-9-]+)?|public/inquiries)$`)
export default defineEventHandler(async event => {
  const path = getRouterParam(event, 'path') || ''
  const method = getMethod(event)
  if (!allowed.test(path) || (path === 'public/inquiries' ? method !== 'POST' : method !== 'GET')) throw createError({ statusCode: 404 })
  let body: unknown
  if (method === 'POST') {
    const raw = await readRawBody(event) || ''
    if (new TextEncoder().encode(raw).length > 24000) throw createError({ statusCode: 413 })
    try { body = JSON.parse(raw) } catch { throw createError({ statusCode: 400 }) }
  }
  try {
    const result = await $fetch<{ code: number; msg: string; data: unknown }>(`${useRuntimeConfig(event).apiBase}/${path}`, { method: method as 'GET' | 'POST', query: getQuery(event), body: body as Record<string, unknown>, timeout: 10000 })
    if (result.code !== 200) throw createError({ statusCode: [400,404,409,429].includes(result.code) ? result.code : 503, statusMessage: result.code === 404 ? 'Not found' : 'Request could not be completed' })
    setHeader(event, 'Cache-Control', 'no-store')
    return result.data
  } catch (error: any) {
    if (error.statusCode && [400,404,409,413,429].includes(error.statusCode)) throw error
    throw createError({ statusCode: 503, statusMessage: 'Content service unavailable' })
  }
})
