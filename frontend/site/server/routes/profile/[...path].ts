export default defineEventHandler(event => {
  const path = getRouterParam(event, 'path') || ''
  if (!/^cms\/[a-f0-9-]{36}\.png$/.test(path)) throw createError({ statusCode: 404 })
  return proxyRequest(event, `${useRuntimeConfig(event).apiBase}/profile/${path}`)
})
