import type { AtlasFilterQuery } from '~/utils/atlasFilterQuery'

export type PhenologySummary = {
  bloom_month_start: number | null
  bloom_month_end: number | null
  bloom_season_tags: string[]
}

export type MorphologySummary = {
  plant_habit: string | null
  leaf_phylotaxy: string | null
  leaf_shape_simple: string | null
  leaf_texture: string | null
  leaf_persistence: string | null
  inflorescence_type: string | null
  flower_symmetry: string | null
  flower_colors: string[]
  display_roles: string[]
}

export type AtlasArticleSummary = {
  id: string
  slug: string
  title_zh: string
  summary_zh: string | null
  class_zh: string | null
  order_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  updated_at: string
  tags: import('~/constants/browse-api').TagSummary[]
  phenology: PhenologySummary
  morphology: MorphologySummary
  cover_url: string | null
}

export type PaginatedAtlasArticles = {
  items: AtlasArticleSummary[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type AtlasListQuery = {
  page: number
  page_size: number
} & AtlasFilterQuery

export function queryParamList(value: unknown): string[] {
  if (typeof value === 'string' && value.trim()) {
    return value.split(',').map(part => part.trim()).filter(Boolean)
  }
  if (Array.isArray(value)) {
    return value.flatMap((item) => {
      if (typeof item === 'string') {
        return item.split(',').map(part => part.trim()).filter(Boolean)
      }
      return []
    })
  }
  return []
}
