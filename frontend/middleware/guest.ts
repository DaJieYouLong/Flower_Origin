import { normalizeRedirect } from '~/utils/safe-redirect'

/** docs/frontend/前端-技术实施要点.md §5.2 — 登录页等：已登录则离开 */
export default defineNuxtRouteMiddleware(async () => {
  const { ensureAuth } = useAuth()
  await ensureAuth()

  const user = useAuthUser().value
  if (!user) return

  const q = normalizeRedirect(useRoute().query.redirect as string | undefined)
  return navigateTo(q ?? '/me/account')
})
