import languages from '../../../shared/locales.json'
// This branch is the Russian edition: Russian is the only language and the site opens in it.
// The shared file also drives the admin, the API whitelist and the sitemap.
export const defaultLocale = 'ru'
export const siteLanguages = [...languages].sort((a, b) => Number(b.code === defaultLocale) - Number(a.code === defaultLocale))
export const localeCodes = siteLanguages.map(item => item.code)
// With a single language every page lives directly under the root (/about, not /ru/about).
// Several languages bring back the /<locale> prefix in front of every path.
export const localePrefix = siteLanguages.length > 1
export function localizedPath(path: string, locale: string) {
  return localePrefix ? path.replace(/^\/[^/]+/, '/' + locale) : path
}
