import type { RouterConfig } from '@nuxt/schema'
import { localePrefix } from '~/utils/locales'

// Pages live under pages/[locale]/ so that several languages can share one set of files.
// A single-language site drops that segment from every path: /about instead of /ru/about.
// The page files, the locale lookup and the content requests stay exactly the same.
export default <RouterConfig>{
  routes(routes) {
    if (localePrefix) return routes
    return routes.map(route => ({
      ...route,
      name: route.name === 'locale' ? 'index' : String(route.name).replace(/^locale-/, ''),
      path: route.path.replace(/^\/:locale\(\)/, '') || '/'
    }))
  }
}
