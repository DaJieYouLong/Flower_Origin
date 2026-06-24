/** @see https://nuxt.com/docs/guide/directory-structure/app/router-options */
import type { RouterConfig } from 'nuxt/schema'

/** 同路径仅改 query（replace）时不应滚回顶部 */
function isSamePathQuerySwitch(path: string, fromPath?: string) {
  return !!fromPath && path === fromPath
}

/** `/p/:slug` 页内 Tab */
function isEntryDetailTabSwitch(path: string, fromPath?: string) {
  return isSamePathQuerySwitch(path, fromPath) && /^\/p\/[^/]+$/.test(path)
}

/** 百科 / 图鉴 / 花历 / 搜索：筛选、分页、专题 chips */
const CATALOG_LIST_PATHS = new Set(['/browse', '/atlas', '/calendar', '/search'])

function isCatalogListQuerySwitch(path: string, fromPath?: string) {
  return isSamePathQuerySwitch(path, fromPath) && CATALOG_LIST_PATHS.has(path)
}

export default <RouterConfig>{
  scrollBehavior(to, from, savedPosition) {
    if (savedPosition) return savedPosition
    if (to.hash) return { el: to.hash, behavior: 'smooth' }
    if (isEntryDetailTabSwitch(to.path, from?.path)) return false
    if (isCatalogListQuerySwitch(to.path, from?.path)) return false
    return { top: 0 }
  },
}
