/** docs/前端-技术实施要点.md §5.2 — 管理员占位，后续对齐角色字段 */
export default defineNuxtRouteMiddleware(() => {
  const user = useAuthUser()
  if (!user.value) {
    return navigateTo(`/login?redirect=${encodeURIComponent(useRoute().fullPath)}`)
  }
  /** TODO: 若 OpenAPI 提供 role / is_admin，这里改为校验 */
})
