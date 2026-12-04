export interface Category { code: string; family: string; nameZh: string; nameEn: string }
export interface ContentImage { url: string; caption: string; source: string; sourcePage: number | null; reference: boolean }
export interface Content { id: number; kind: string; locale: string; slug: string; category: string; title: string; summary: string; body: string; cover: string; gallery: ContentImage[]; status: string; publishedAt: string; translations?: { locale: string; slug: string }[] }
export interface ContentList { rows: Content[]; total: number; page: number }
