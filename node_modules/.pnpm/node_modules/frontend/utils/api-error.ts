import type { FetchError } from 'ofetch'
import type { ApiErrorBody } from '~/types/api'

export function getApiErrorMessage(err: unknown, fallback = '请求失败，请稍后重试'): string {
  const fetchErr = err as FetchError<ApiErrorBody>
  const detail = fetchErr?.data?.detail
  if (typeof detail === 'string' && detail.length > 0) return detail
  if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg
  return fallback
}

export function getApiFieldError(err: unknown, field: string): string | null {
  const fetchErr = err as FetchError<ApiErrorBody>
  const detail = fetchErr?.data?.detail
  if (!Array.isArray(detail)) return null
  const hit = detail.find((item) => item.loc.includes(field))
  return hit?.msg ?? null
}
