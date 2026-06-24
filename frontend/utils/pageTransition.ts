import type { RouteLocationNormalized } from 'vue-router'
import { MAIN_NAV_PATHS } from '~/constants/main-nav'

export type PageTransitionName = 'page-fade' | 'page-slide-forward' | 'page-slide-back'

export type PageTransitionProps = {
  name: PageTransitionName
  /** 避免 out-in 在 Suspense 等待期间出现空白主内容区 */
  mode?: 'default' | 'in-out' | 'out-in'
}

const CATALOG_LIST_PATHS = new Set(['/browse', '/atlas', '/calendar', '/search'])
const ENTRY_DETAIL_PATH = /^\/p\/[^/]+$/

function mainNavIndex(path: string): number {
  return MAIN_NAV_PATHS.indexOf(path as (typeof MAIN_NAV_PATHS)[number])
}

/** 同路径仅 query / hash 变更：条目 Tab、筛选、分页等 */
export function shouldSkipPageTransition(from: RouteLocationNormalized, to: RouteLocationNormalized): boolean {
  return from.path === to.path
}

/** 根据主导航顺序决定横向滑动方向，其余路由用淡入淡出 */
export function resolvePageTransitionName(fromPath: string, toPath: string): PageTransitionName {
  const fromIdx = mainNavIndex(fromPath)
  const toIdx = mainNavIndex(toPath)

  if (fromIdx >= 0 && toIdx >= 0 && fromIdx !== toIdx)
    return toIdx > fromIdx ? 'page-slide-forward' : 'page-slide-back'

  if (CATALOG_LIST_PATHS.has(fromPath) && CATALOG_LIST_PATHS.has(toPath) && fromPath !== toPath)
    return 'page-fade'

  if (ENTRY_DETAIL_PATH.test(fromPath) || ENTRY_DETAIL_PATH.test(toPath))
    return 'page-fade'

  return 'page-fade'
}

export function resolvePageTransitionProps(
  from: RouteLocationNormalized,
  to: RouteLocationNormalized,
): PageTransitionProps | false {
  if (shouldSkipPageTransition(from, to))
    return false

  return {
    name: resolvePageTransitionName(from.path, to.path),
    mode: 'default',
  }
}