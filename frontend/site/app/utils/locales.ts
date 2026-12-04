import languages from '../../../shared/locales.json'
export const siteLanguages = languages
export const localeCodes = languages.map(item => item.code)
export function localizedPath(path: string, locale: string) {
  return path.replace(/^\/[^/]+/, '/' + locale)
}

