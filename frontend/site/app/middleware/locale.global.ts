import { defaultLocale, localeCodes } from '~/utils/locales'
export default defineNuxtRouteMiddleware(to => {
  if (to.path === '/') return navigateTo('/' + defaultLocale, { redirectCode: 302 })
  if (!localeCodes.includes(String(to.params.locale))) throw createError({ statusCode: 404, statusMessage: 'Page not found' })
})
