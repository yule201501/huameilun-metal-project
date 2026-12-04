import type { Content, ContentImage } from '~/types/content'
export function productImages(item: Content): ContentImage[] {
  const gallery = item.gallery || []
  const cover = gallery.find(image => image.url === item.cover)
  const ordered = item.cover ? [cover || { url: item.cover, caption: item.title, source: '', sourcePage: null, reference: false }, ...gallery] : gallery
  return ordered.filter((image, index) => ordered.findIndex(other => other.url === image.url) === index)
}
