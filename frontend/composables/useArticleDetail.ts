import type { FetchError } from 'ofetch'
import type { ArticleDetail } from '~/types/api'

function isNotFoundError(error: unknown): boolean {
  if (typeof error !== 'object' || error === null)
    return false
  const err = error as { statusCode?: number, status?: number }
  return err.statusCode === 404 || err.status === 404
}

function extractSlugFromArticleLocation(location: string | null | undefined): string | null {
  if (!location?.trim())
    return null
  const match = location.match(/\/articles\/([^/?#]+)/)
  if (!match?.[1])
    return null
  try {
    return decodeURIComponent(match[1])
  }
  catch {
    return match[1]
  }
}

async function followArticleSlugRedirect(api: ReturnType<typeof useApiFetch>, newSlug: string) {
  const route = useRoute()
  const targetPath = `/p/${newSlug}`
  const query = { ...route.query }
  if (import.meta.server) {
    await navigateTo({ path: targetPath, query }, { redirectCode: 301, replace: true })
  }
  else {
    await navigateTo({ path: targetPath, query }, { replace: true })
  }
  return api<ArticleDetail>(`/api/v1/articles/${encodeURIComponent(newSlug)}`)
}

/**
 * 公共条目详情：GET /api/v1/articles/{slug}（仅 published）。
 * 404 返回 null；301 旧 slug 重定向至 canonical `/p/{slug}`。
 */
export function useArticleDetail(slug: MaybeRefOrGetter<string>) {
  const api = useApiFetch()
  const slugValue = computed(() => {
    const raw = toValue(slug).trim()
    return raw.length > 0 && raw !== 'unknown' ? raw : ''
  })

  return useAsyncData(
    () => `article-detail:${slugValue.value}`,
    async () => {
      const s = slugValue.value
      if (!s)
        return null

      try {
        return await api<ArticleDetail>(`/api/v1/articles/${encodeURIComponent(s)}`, {
          redirect: 'manual',
        })
      }
      catch (error) {
        const fetchError = error as FetchError
        const status = fetchError.statusCode ?? fetchError.status
        if (status === 301) {
          const newSlug = extractSlugFromArticleLocation(fetchError.response?.headers.get('location'))
          if (newSlug)
            return followArticleSlugRedirect(api, newSlug)
        }
        if (isNotFoundError(error))
          return null
        throw error
      }
    },
    { watch: [slugValue] },
  )
}
