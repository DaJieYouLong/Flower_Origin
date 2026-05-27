import type { AtlasListQuery, PaginatedAtlasArticles } from '~/types/api'
import { appendAtlasFilterParams } from '~/utils/atlasFilterQuery'

function serializeAtlasQuery(query: AtlasListQuery) {
  const params = new URLSearchParams()
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  appendAtlasFilterParams(params, query)
  return params.toString()
}

export function useAtlasArticleList(query: MaybeRefOrGetter<AtlasListQuery>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `atlas-list:${serializeAtlasQuery(queryValue.value)}`,
    () => api<PaginatedAtlasArticles>(`/api/v1/atlas/articles?${serializeAtlasQuery(queryValue.value)}`),
    { watch: [queryValue] },
  )
}
