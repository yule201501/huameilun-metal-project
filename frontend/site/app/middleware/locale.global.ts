import { defaultLocale, localeCodes, localePrefix } from '~/utils/locales'
export default defineNuxtRouteMiddleware(to => {
  // A single-language site carries no locale segment in its paths: there is nothing to redirect or validate.
  if (!localePrefix) return
  if (to.path === '/') return navigateTo('/' + defaultLocale, { redirectCode: 302 })
  if (!localeCodes.includes(String(to.params.locale))) throw createError({ statusCode: 404, statusMessage: 'Page not found' })
})
