import { queryParamStr } from '~/constants/curated-catalog'
import type { BrowseListQuery } from '~/types/api'

const DEFAULT_PAGE_SIZE = 20

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

export function useBrowseQuery() {
  const route = useRoute()

  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))
  const tag = computed(() => queryParamStr(route.query.tag))
  const family = computed(() => queryParamStr(route.query.family))
  const genus = computed(() => queryParamStr(route.query.genus))

  const listQuery = computed((): BrowseListQuery => ({
    page: page.value,
    page_size: pageSize.value,
    ...(tag.value ? { tag: tag.value } : {}),
    ...(family.value ? { family: family.value } : {}),
    ...(genus.value ? { genus: genus.value } : {}),
  }))

  function buildBrowseLocation(overrides: Partial<BrowseListQuery> = {}) {
    const merged: BrowseListQuery = {
      ...listQuery.value,
      ...overrides,
    }
    const query: Record<string, string> = {}
    if (merged.page > 1)
      query.page = String(merged.page)
    if (merged.page_size !== DEFAULT_PAGE_SIZE)
      query.page_size = String(merged.page_size)
    if (merged.tag)
      query.tag = merged.tag
    if (merged.family)
      query.family = merged.family
    if (merged.genus)
      query.genus = merged.genus
    return { path: '/browse' as const, query }
  }

  return {
    page,
    pageSize,
    tag,
    family,
    genus,
    listQuery,
    buildBrowseLocation,
  }
}
