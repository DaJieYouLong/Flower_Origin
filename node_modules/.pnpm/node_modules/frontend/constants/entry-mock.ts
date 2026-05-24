/**
 * 条目 `/p/:slug` 占位：与首页策展 `FEATURED_FLORIOGRAPHY` 同源。
 * 正式上线后由 OpenAPI / Markdown 字段替换。
 *
 * 页内 Tab 深链 query 取值须与 《前端路由与页面功能》§2.5 一致：
 * `?tab=wiki | care | atlas | sources`（百科 / 养护 / 图鉴 / 来源）。
 */
import { FEATURED_FLORIOGRAPHY } from '~/constants/home-featured-floriography'

export type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'

/** 单字段暂无数据时的站内统一文案（与设计文档「占位」措辞一致）。 */
export const FIELD_MISSING_HINT = '暂未收录'

/** 策展花卉 slug → 数据；未知 slug 为 undefined。 */
export function getFeaturedEntryBySlug(slug: string): (typeof FEATURED_FLORIOGRAPHY)[number] | undefined {
  const key = slug.trim().toLowerCase()
  return FEATURED_FLORIOGRAPHY.find((e) => e.slug.toLowerCase() === key)
}

/** 百科 Tab 兜底说明（无策展数据或非策展 slug）。 */
export const MOCK_ARTICLE_NOTICE =
  '以下正文由首页策展占位数据临时合成；数据来源与审稿流程上线后，将替换为条目「百科」页的 Markdown 主文。'

export const MOCK_SOURCES_NOTICE = '参考文献、数据库来源与第三方署名链接暂未录入；上线后将在此处列出可追溯来源。'

export const MOCK_GALLERY_EXTRA_NOTICE = '更多花期照片、图谱与鉴别用影像暂未录入。'
