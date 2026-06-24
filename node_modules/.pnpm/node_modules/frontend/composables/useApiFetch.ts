/**
 * docs/frontend/前端-技术实施要点.md §4 — 基于 $fetch、`credentials: 'include'`、统一 baseURL。
 */
export function useApiFetch() {
  const config = useRuntimeConfig()
  const base = stripTrailingSlash(String(config.public.apiBase ?? ''))

  return $fetch.create({
    baseURL: base.length > 0 ? base : '',
    credentials: 'include',
    timeout: 20_000,
    headers: { Accept: 'application/json' },
    onRequest({ options }) {
      const method = (options.method ?? 'GET').toUpperCase()
      if (method === 'GET' || method === 'HEAD') return

      const incoming = options.headers ?? {}
      const headers = incoming instanceof Headers ? incoming : new Headers(incoming as HeadersInit)
      if (options.body instanceof FormData) {
        headers.delete('Content-Type')
        options.headers = headers
        return
      }
      if (!headers.has('Content-Type')) {
        headers.set('Content-Type', 'application/json')
      }
      options.headers = headers
    },
    onResponseError({ response, request }) {
      if (response.status !== 401 || !import.meta.client)
        return
      const url = typeof request === 'string' ? request : request.url
      if (url.includes('/api/v1/me'))
        return
      const { handleSessionExpired } = useAuth()
      handleSessionExpired()
    },
  })
}

function stripTrailingSlash(s: string) {
  return s.replace(/\/$/, '')
}
