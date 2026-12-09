import languages from '../../../shared/locales.json'
// The site opens in English and lists it first. The shared file keeps its own order, which the admin also reads.
export const defaultLocale = 'en'
export const siteLanguages = [...languages].sort((a, b) => Number(b.code === defaultLocale) - Number(a.code === defaultLocale))
export const localeCodes = siteLanguages.map(item => item.code)
export function localizedPath(path: string, locale: string) {
  return path.replace(/^\/[^/]+/, '/' + locale)
}
