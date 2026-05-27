import type { AtlasFilterQuery } from '~/utils/atlasFilterQuery'
import type { ArticleSummary } from '~/constants/browse-api'

export type SearchSort = 'relevance' | 'updated_at'

export type SearchListQuery = {
  q?: string
  page: number
  page_size: number
  sort?: SearchSort
  tag?: string
  family?: string
  genus?: string
} & AtlasFilterQuery

export type SearchResultItem = ArticleSummary & {
  match_snippet: string | null
}

export type SearchResponse = {
  items: SearchResultItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
  suggestions: string[]
}
