/**
 * 开放重定向防护 — docs/frontend/前端-技术实施要点.md §5.3 / 前端-路由与页面功能.md §1.5
 */
export function assertSafeRedirect(path: string | undefined | null): string | null {
  if (!path || typeof path !== 'string') return null
  const trimmed = path.trim()
  if (!trimmed.startsWith('/') || trimmed.startsWith('//')) return null
  if (/^https?:/i.test(trimmed) || /^javascript:/i.test(trimmed) || trimmed.includes('\\')) {
    return null
  }
  if (trimmed.includes('\u0000')) return null
  return trimmed
}

export function normalizeRedirect(searchRedirect: unknown): string | null {
  const r = typeof searchRedirect === 'string' ? searchRedirect : null
  return assertSafeRedirect(r)
}
