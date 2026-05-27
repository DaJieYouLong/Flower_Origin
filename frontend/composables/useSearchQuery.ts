import { queryParamStr } from '~/constants/curated-catalog'
import type { SearchListQuery, SearchSort } from '~/constants/search-api'
import { appendAtlasFilterLocationQuery, parseAtlasFilterQuery } from '~/utils/atlasFilterQuery'

const DEFAULT_PAGE_SIZE = 20

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

export function useSearchQuery() {
  const route = useRoute()

  const q = computed(() => (queryParamStr(route.query.q) ?? '').trim())
  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))
  const sort = computed((): SearchSort =>
    queryParamStr(route.query.sort) === 'updated_at' ? 'updated_at' : 'relevance',
  )
  const tag = computed(() => queryParamStr(route.query.tag))
  const family = computed(() => queryParamStr(route.query.family))
  const genus = computed(() => queryParamStr(route.query.genus))
  const atlasFilters = computed(() => parseAtlasFilterQuery(route.query as Record<string, unknown>))

  const listQuery = computed((): SearchListQuery => ({
    ...(q.value ? { q: q.value } : {}),
    page: page.value,
    page_size: pageSize.value,
    ...(sort.value !== 'relevance' ? { sort: sort.value } : {}),
    ...(tag.value ? { tag: tag.value } : {}),
    ...(family.value ? { family: family.value } : {}),
    ...(genus.value ? { genus: genus.value } : {}),
    ...atlasFilters.value,
  }))

  const hasStructuredFilters = computed(() =>
    !!tag.value
    || !!family.value
    || !!genus.value
    || Object.keys(atlasFilters.value).length > 0,
  )

  function buildSearchLocation(overrides: Partial<SearchListQuery> = {}) {
    const merged: SearchListQuery = {
      ...listQuery.value,
      ...overrides,
    }
    const query: Record<string, string | string[]> = {}
    if (merged.q)
      query.q = merged.q
    if (merged.page > 1)
      query.page = String(merged.page)
    if (merged.page_size !== DEFAULT_PAGE_SIZE)
      query.page_size = String(merged.page_size)
    if (merged.sort && merged.sort !== 'relevance')
      query.sort = merged.sort
    if (merged.tag)
      query.tag = merged.tag
    if (merged.family)
      query.family = merged.family
    if (merged.genus)
      query.genus = merged.genus
    appendAtlasFilterLocationQuery(query, merged)
    return { path: '/search' as const, query }
  }

  return {
    q,
    page,
    pageSize,
    sort,
    tag,
    family,
    genus,
    atlasFilters,
    hasStructuredFilters,
    listQuery,
    buildSearchLocation,
  }
}
