import { normalizeRedirect } from '~/utils/safe-redirect'

/** docs/frontend/前端-技术实施要点.md §5.2 — 管理员路由 */
export default defineNuxtRouteMiddleware(async () => {
  const { ensureAuth } = useAuth()
  await ensureAuth()

  const user = useAuthUser().value
  if (!user) {
    return navigateTo(`/login?redirect=${encodeURIComponent(useRoute().fullPath)}`)
  }
  if (user.role !== 'admin') {
    throw createError({
      statusCode: 403,
      statusMessage: '需要管理员权限',
    })
  }
})
