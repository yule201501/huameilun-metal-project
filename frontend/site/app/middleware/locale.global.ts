export default defineNuxtRouteMiddleware(to => {
  if (to.path === '/') return navigateTo('/zh-CN', { redirectCode: 302 })
  if (!['zh-CN','en'].includes(String(to.params.locale))) throw createError({ statusCode: 404, statusMessage: 'Page not found' })
})
