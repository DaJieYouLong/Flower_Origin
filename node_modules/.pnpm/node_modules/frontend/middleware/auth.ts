/** docs/frontend/前端-技术实施要点.md §5.2 — /me/*、需登录路由 */
export default defineNuxtRouteMiddleware(async () => {
  const { ensureAuth } = useAuth()
  await ensureAuth()

  if (!useAuthUser().value) {
    const path = useRoute().fullPath
    return navigateTo(`/login?redirect=${encodeURIComponent(path)}`)
  }
})
