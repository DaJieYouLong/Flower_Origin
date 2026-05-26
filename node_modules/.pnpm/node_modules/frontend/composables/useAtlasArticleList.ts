import type { AtlasListQuery, PaginatedAtlasArticles } from '~/types/api'

function serializeAtlasQuery(query: AtlasListQuery) {
  const params = new URLSearchParams()
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  for (const season of query.bloom_season ?? [])
    params.append('bloom_season', season)
  if (query.plant_habit)
    params.set('plant_habit', query.plant_habit)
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
