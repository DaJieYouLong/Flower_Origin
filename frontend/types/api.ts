/** 与 backend/openapi.json 对齐的手写 DTO；变更 API 后请 `pnpm openapi:types` 并核对 `types/api.generated.ts`。 */

export type UserPublic = {
  id: string
  email: string
  email_verified: boolean
  display_name: string | null
  role: 'user' | 'admin' | string
  created_at: string
}

export type ArticleAdminDetail = {
  id: string
  slug: string
  title_zh: string
  status: 'draft' | 'pending_review' | 'published' | 'rejected'
  body_zh: string | null
  summary_zh: string | null
  class_zh: string | null
  order_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  scientific_name: string | null
  created_at: string
  updated_at: string
}

export type { ArticleCare } from '~/constants/article-care'
import type { ArticleCare } from '~/constants/article-care'
export type { ArticleSource } from '~/constants/article-sources'
import type { ArticleSource } from '~/constants/article-sources'
import type { TagSummary } from '~/constants/browse-api'

/** 公共条目详情（M0/M2，与 backend ArticleDetail 对齐） */
export type ArticleImage = {
  id: string
  object_key: string
  public_url: string | null
  caption: string | null
  sort_order: number
  is_cover: boolean
  mime: string
  width: number | null
  height: number | null
  source_url: string | null
  license: string | null
}

export type ArticleDetail = {
  id: string
  slug: string
  title_zh: string
  summary_zh: string | null
  class_zh: string | null
  order_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  scientific_name: string | null
  body_zh: string | null
  care: ArticleCare
  phenology?: import('~/constants/atlas-api').PhenologySummary
  morphology?: import('~/constants/atlas-api').MorphologySummary
  sources: ArticleSource[]
  aliases: string[]
  tags: TagSummary[]
  atlas_images: ArticleImage[]
  cover_url: string | null
  disclaimer_anchor: boolean
  created_at: string
  updated_at: string
}

export type {
  ArticleSummary,
  BrowseListQuery,
  PaginatedArticles,
  TagSummary,
} from '~/constants/browse-api'

export type {
  AtlasArticleSummary,
  AtlasListQuery,
  PaginatedAtlasArticles,
  PhenologySummary,
  MorphologySummary,
} from '~/constants/atlas-api'

export type {
  SearchListQuery,
  SearchResponse,
  SearchResultItem,
  SearchSort,
} from '~/constants/search-api'

export type ApiValidationErrorItem = {
  loc: (string | number)[]
  msg: string
  type?: string
}

export type ApiErrorBody = {
  detail?: string | ApiValidationErrorItem[]
}
