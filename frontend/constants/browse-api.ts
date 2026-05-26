/** 与 backend/openapi ArticleSummary / TagSummary 对齐（M2 browse） */

export type TagSummary = {
  slug: string
  name_zh: string
}

export type ArticleSummary = {
  id: string
  slug: string
  title_zh: string
  summary_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  updated_at: string
  tags: TagSummary[]
}

export type PaginatedArticles = {
  items: ArticleSummary[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type BrowseListQuery = {
  page: number
  page_size: number
  tag?: string
  family?: string
  genus?: string
}

/** 与 M2 种子 `seed_m2_browse.py` 一致，用于 browse 顶栏 tag chips */
export const BROWSE_TAG_CHIPS: readonly TagSummary[] = [
  { slug: 'aquatic', name_zh: '水生' },
  { slug: 'sun-loving', name_zh: '喜阳' },
  { slug: 'shade-loving', name_zh: '耐阴' },
  { slug: 'cool-climate', name_zh: '冷凉' },
] as const
