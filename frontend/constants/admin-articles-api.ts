import type { ArticleAdminDetail } from '~/types/api'

export type ArticleAdminListItem = {
  id: string
  slug: string
  title_zh: string
  status: ArticleAdminDetail['status']
  updated_at: string
}

export type PaginatedAdminArticles = {
  items: ArticleAdminListItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type PurgeArticleResponse = {
  status: string
  message: string
  slug: string | null
  article_id: string | null
}

export const ARTICLE_STATUS_LABELS: Record<ArticleAdminDetail['status'], string> = {
  draft: '草稿',
  pending_review: '待审核',
  published: '已发布',
  rejected: '已驳回',
}
