/** 与 backend/openapi ArticleSummary / TagSummary 对齐 */

export type TagSummary = {
  slug: string
  name_zh: string
}

export type ArticleSummary = {
  id: string
  slug: string
  title_zh: string
  summary_zh: string | null
  class_zh: string | null
  order_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  updated_at: string
  tags: TagSummary[]
  cover_url?: string | null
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
  taxon_class?: string
  taxon_order?: string
  family?: string
  genus?: string
  topic?: string
}

export type BrowseTaxonomyFacets = {
  taxon_class: string[]
  taxon_order: string[]
  family: string[]
  genus: string[]
}

/** 专题推荐 chips（与 tags.slug 对应，kind=topic） */
export const BROWSE_TOPIC_CHIPS: readonly TagSummary[] = [
  { slug: 'aquatic', name_zh: '水生专题' },
  { slug: 'sun-loving', name_zh: '喜阳精选' },
  { slug: 'shade-loving', name_zh: '耐阴精选' },
  { slug: 'cool-climate', name_zh: '冷凉地区' },
] as const

/** @deprecated 使用 BROWSE_TOPIC_CHIPS */
export const BROWSE_TAG_CHIPS = BROWSE_TOPIC_CHIPS
