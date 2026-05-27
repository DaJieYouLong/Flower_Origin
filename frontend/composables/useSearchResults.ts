import type { SearchListQuery, SearchResponse } from '~/constants/search-api'
import { appendAtlasFilterParams } from '~/utils/atlasFilterQuery'

function serializeSearchQuery(query: SearchListQuery) {
  const params = new URLSearchParams()
  if (query.q)
    params.set('q', query.q)
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  if (query.sort && query.sort !== 'relevance')
    params.set('sort', query.sort)
  if (query.tag)
    params.set('tag', query.tag)
  if (query.family)
    params.set('family', query.family)
  if (query.genus)
    params.set('genus', query.genus)
  appendAtlasFilterParams(params, query)
  return params.toString()
}

export function useSearchResults(query: MaybeRefOrGetter<SearchListQuery>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `search:${serializeSearchQuery(queryValue.value)}`,
    () => api<SearchResponse>(`/api/v1/search?${serializeSearchQuery(queryValue.value)}`),
    { watch: [queryValue] },
  )
}
