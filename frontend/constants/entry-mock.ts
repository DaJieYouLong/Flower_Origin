/**
 * 条目 `/p/:slug` 占位：首页策展 + M2 API 种子 slug 兜底。
 */
import { FEATURED_FLORIOGRAPHY } from '~/constants/home-featured-floriography'
import { M2_DEMO_ENTRIES } from '~/constants/m2-demo-entries'

export type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'
export { M2_DEMO_ENTRIES, M2_DEMO_SLUGS } from '~/constants/m2-demo-entries'

/** 单字段暂无数据时的站内统一文案（与设计文档「占位」措辞一致）。 */
export const FIELD_MISSING_HINT = '暂未收录'

const ENTRY_LOOKUP = [...M2_DEMO_ENTRIES, ...FEATURED_FLORIOGRAPHY]

/** 策展 / M2 演示 slug → 数据；未知 slug 为 undefined。 */
export function getFeaturedEntryBySlug(slug: string): (typeof FEATURED_FLORIOGRAPHY)[number] | undefined {
  const key = slug.trim().toLowerCase()
  return ENTRY_LOOKUP.find((e) => e.slug.toLowerCase() === key)
}

/** 百科 Tab 兜底说明（无策展数据或非策展 slug）。 */
export const MOCK_ARTICLE_NOTICE =
  '以下正文由首页策展占位数据临时合成；数据来源与审稿流程上线后，将替换为条目「百科」页的 Markdown 主文。'

export const MOCK_SOURCES_NOTICE = '参考文献、数据库来源与第三方署名链接暂未录入；上线后将在此处列出可追溯来源。'

export const MOCK_GALLERY_EXTRA_NOTICE = '更多花期照片、图谱与鉴别用影像暂未录入。'
