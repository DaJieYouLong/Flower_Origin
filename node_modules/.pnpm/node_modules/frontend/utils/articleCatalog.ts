import { CATALOG_FIELD_MISSING } from '~/constants/curated-catalog'
import type { CuratedCatalogRecord } from '~/constants/curated-catalog'
import type { ArticleSummary, AtlasArticleSummary } from '~/types/api'

const DEFAULT_COVER_FALLBACK = 'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

/** 将 API 列表项映射为 CatalogPlantCard 可消费的策展形状（无配图时用纸感垫底）。 */
export function articleSummaryToCatalogRecord(article: ArticleSummary): CuratedCatalogRecord {
  const tagLine = article.tags.map((t) => t.name_zh).join(' · ')
  return {
    slug: article.slug,
    commonName: article.title_zh,
    coreHabit: article.family_zh && article.genus_zh
      ? `${article.family_zh} · ${article.genus_zh}`
      : article.family_zh ?? article.genus_zh ?? CATALOG_FIELD_MISSING,
    regionTip: CATALOG_FIELD_MISSING,
    floriography: tagLine || CATALOG_FIELD_MISSING,
    introversion: article.summary_zh?.trim() || '暂无摘要，请进入条目页阅读正文。',
    coverPhoto: '',
    coverFallback: DEFAULT_COVER_FALLBACK,
    browseThermal: 'all',
    bloomSeasonTags: [],
    plantHabit: null,
  }
}

/** 图鉴列表：附带 phenology / morphology 供 atlas 卡片 variant 使用。 */
export function atlasArticleToCatalogRecord(article: AtlasArticleSummary): CuratedCatalogRecord {
  const base = articleSummaryToCatalogRecord(article)
  return {
    ...base,
    bloomSeasonTags: article.phenology?.bloom_season_tags ?? [],
    plantHabit: article.morphology?.plant_habit ?? null,
  }
}
