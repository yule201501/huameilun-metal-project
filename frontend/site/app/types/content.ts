export interface Category { code: string; family: string; nameZh: string; nameEn: string }
export interface Content { id: number; kind: string; locale: string; slug: string; category: string; title: string; summary: string; body: string; cover: string; status: string; publishedAt: string; translations?: { locale: string; slug: string }[] }
export interface ContentList { rows: Content[]; total: number; page: number }
