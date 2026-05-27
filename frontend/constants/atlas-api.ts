import type { ArticleSummary } from '~/constants/browse-api'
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
  inflorescence_type: string | null
  flower_symmetry: string | null
  flower_colors: string[]
}

export type AtlasArticleSummary = ArticleSummary & {
  phenology: PhenologySummary
  morphology: MorphologySummary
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
    return value.split(',').map((part) => part.trim()).filter(Boolean)
  }
  if (Array.isArray(value)) {
    return value.flatMap((item) =>
      typeof item === 'string'
        ? item.split(',').map((part) => part.trim()).filter(Boolean)
        : [],
    )
  }
  return []
}
