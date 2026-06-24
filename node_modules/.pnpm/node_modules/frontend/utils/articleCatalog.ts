import type { TagSummary } from '~/constants/browse-api'
import type { CalendarArticleSummary } from '~/constants/calendar-api'
import type { ArticleSummary, AtlasArticleSummary } from '~/types/api'
export type CatalogCardRecord = {
  slug: string
  title_zh: string
  summary_zh: string
  scientific_name: string | null
  cover_url: string | null
  coverFallback: string
  tags: TagSummary[]
  bloomSeasonTags: readonly string[]
  plantHabit: string | null
  flowerColors: readonly string[]
}

const DEFAULT_COVER_FALLBACK = 'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

function baseFromArticleSummary(article: ArticleSummary): CatalogCardRecord {
  return {
    slug: article.slug,
    title_zh: article.title_zh,
    summary_zh: article.summary_zh?.trim() || '暂无摘要，请进入条目页阅读正文。',
    scientific_name: null,
    cover_url: article.cover_url ?? null,
    coverFallback: DEFAULT_COVER_FALLBACK,
    tags: article.tags ?? [],
    bloomSeasonTags: [],
    plantHabit: null,
    flowerColors: [],
  }
}

export function articleSummaryToCatalogRecord(article: ArticleSummary): CatalogCardRecord {
  return baseFromArticleSummary(article)
}

export function atlasArticleToCatalogRecord(article: AtlasArticleSummary): CatalogCardRecord {
  const base = baseFromArticleSummary(article)
  return {
    ...base,
    cover_url: article.cover_url ?? null,
    bloomSeasonTags: article.phenology?.bloom_season_tags ?? [],
    plantHabit: article.morphology?.plant_habit ?? null,
    flowerColors: article.morphology?.flower_colors ?? [],
  }
}

export function calendarArticleToCatalogRecord(article: CalendarArticleSummary): CatalogCardRecord {
  const base = baseFromArticleSummary(article)
  return {
    ...base,
    cover_url: article.cover_url ?? null,
    bloomSeasonTags: article.phenology?.bloom_season_tags ?? [],
    plantHabit: null,
    flowerColors: [],
  }
}

/** @deprecated 请改用 PlantCard 组件 */
export function articleSummaryToCatalogRecordLegacy(article: ArticleSummary): CatalogCardRecord {
  return articleSummaryToCatalogRecord(article)
}
