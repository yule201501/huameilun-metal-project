import request from '@/utils/request'
export const categories = () => request({ url: '/public/categories' })
export const listContent = params => request({ url: '/cms/contents', params })
export const getContent = id => request({ url: `/cms/contents/${id}` })
export const saveContent = (id, data) => request({ url: '/cms/contents' + (id ? `/${id}` : ''), method: id ? 'put' : 'post', data })
export const deleteContent = id => request({ url: `/cms/contents/${id}`, method: 'delete' })
export const uploadCover = data => request({ url: '/cms/media', method: 'post', data, headers: { 'Content-Type': undefined, repeatSubmit: false } })
export const listInquiries = params => request({ url: '/cms/inquiries', params })
export const saveInquiry = (id, data) => request({ url: `/cms/inquiries/${id}`, method: 'put', data })
