/** 顶栏主导航顺序（与横向页面过渡方向对齐） */
export const MAIN_NAV_ITEMS = [
  { label: '首页', to: '/' },
  { label: '百科浏览', to: '/browse' },
  { label: '图鉴', to: '/atlas' },
  { label: '花历', to: '/calendar' },
] as const

export const MAIN_NAV_PATHS = MAIN_NAV_ITEMS.map(item => item.to)

export type MainNavPath = (typeof MAIN_NAV_PATHS)[number]
