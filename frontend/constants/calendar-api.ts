import type { PhenologySummary } from '~/constants/atlas-api'
import type { TagSummary } from '~/constants/browse-api'

export type CalendarArticleSummary = {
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
  phenology: PhenologySummary
  cover_url: string | null
}

export type PaginatedCalendarArticles = {
  items: CalendarArticleSummary[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type CalendarListQuery = {
  page: number
  page_size: number
  month?: number
  season?: string
}
