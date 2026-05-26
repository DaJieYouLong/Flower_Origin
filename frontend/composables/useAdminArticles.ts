import type {
  ArticleAdminListItem,
  PaginatedAdminArticles,
  PurgeArticleResponse,
} from '~/constants/admin-articles-api'
import type { ArticleAdminDetail } from '~/types/api'

export function useAdminArticles() {
  const api = useApiFetch()

  function listArticles(page = 1, pageSize = 50, status?: string) {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    })
    if (status)
      params.set('status', status)
    return api<PaginatedAdminArticles>(`/api/v1/admin/articles?${params.toString()}`)
  }

  function getArticle(id: string) {
    return api<ArticleAdminDetail>(`/api/v1/admin/articles/${encodeURIComponent(id)}`)
  }

  function createArticle(body: Record<string, unknown>) {
    return api<ArticleAdminDetail>('/api/v1/admin/articles', {
      method: 'POST',
      body,
    })
  }

  function updateArticle(id: string, body: Record<string, unknown>) {
    return api<ArticleAdminDetail>(`/api/v1/admin/articles/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body,
    })
  }

  async function purgeArticleCache(payload: { slug?: string, article_id?: string }) {
    try {
      return await api<PurgeArticleResponse>('/api/v1/admin/cache/purge-article', {
        method: 'POST',
        body: payload,
      })
    }
    catch (err: unknown) {
      const response = (err as { response?: Response, data?: PurgeArticleResponse }).response
      const data = (err as { data?: PurgeArticleResponse }).data
      if (response?.status === 501 && data)
        return data
      throw err
    }
  }

  return {
    listArticles,
    getArticle,
    createArticle,
    updateArticle,
    purgeArticleCache,
  }
}

export type { ArticleAdminListItem }
