/**
 * docs/前端-技术实施要点.md §4 — 基于 $fetch、`credentials: 'include'`、统一 baseURL。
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
      if (!headers.has('Content-Type')) {
        headers.set('Content-Type', 'application/json')
      }
      options.headers = headers
    },
    onResponseError({ response }) {
      if (response.status === 401 && import.meta.client) {
        const { handleSessionExpired } = useAuth()
        handleSessionExpired()
      }
    },
  })
}

function stripTrailingSlash(s: string) {
  return s.replace(/\/$/, '')
}
