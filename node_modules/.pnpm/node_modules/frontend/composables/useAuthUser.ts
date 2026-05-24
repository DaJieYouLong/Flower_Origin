export type AuthUserLite = {
  id: string
  displayName: string
}

/**
 * 「我是谁」占位：对齐 docs §5 HttpOnly JWT + GET /api/me（路径以 OpenAPI 为准）。
 * 后端就绪后在此处拉取 `/api/me`，失败则置 null。
 */
export function useAuthUser() {
  return useState<AuthUserLite | null>('auth:user', () => null)
}
