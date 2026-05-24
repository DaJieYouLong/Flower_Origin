import { normalizeRedirect } from '~/utils/safe-redirect'

/** docs/前端-技术实施要点.md §5.2 — 登录页等：已登录则离开 */
export default defineNuxtRouteMiddleware(() => {
  const user = useAuthUser()
  if (!user.value) return
  const q = normalizeRedirect(useRoute().query.redirect as string | undefined)
  return navigateTo(q ?? '/')
})
