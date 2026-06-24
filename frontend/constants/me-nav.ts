export type MeNavItem = {
  label: string
  to: string
  adminOnly?: boolean
}

/** 个人中心二级导航 — 与 docs/frontend/前端-路由与页面功能.md §1.3⑥ 对齐 */
export const ME_NAV_ITEMS: MeNavItem[] = [
  { label: '帐户与安全', to: '/me/account' },
  { label: '我的收藏', to: '/me/favorites' },
  { label: '我的笔记', to: '/me/notes' },
  { label: '我的贡献', to: '/me/contributions' },
  { label: '通知', to: '/me/notifications' },
]

export const ADMIN_NAV_ITEM: MeNavItem = {
  label: '管理后台',
  to: '/admin',
  adminOnly: true,
}

export function meNavItemsForUser(role: string | undefined): MeNavItem[] {
  const items = [...ME_NAV_ITEMS]
  if (role === 'admin')
    items.push(ADMIN_NAV_ITEM)
  return items
}
