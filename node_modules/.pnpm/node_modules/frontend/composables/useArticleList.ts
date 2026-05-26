import type { BrowseListQuery, PaginatedArticles } from '~/types/api'

function serializeBrowseQuery(query: BrowseListQuery) {
  const params = new URLSearchParams()
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  if (query.tag)
    params.set('tag', query.tag)
  if (query.family)
    params.set('family', query.family)
  if (query.genus)
    params.set('genus', query.genus)
  return params.toString()
}

export function useArticleList(query: MaybeRefOrGetter<BrowseListQuery>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `article-list:${serializeBrowseQuery(queryValue.value)}`,
    () => api<PaginatedArticles>(`/api/v1/articles?${serializeBrowseQuery(queryValue.value)}`),
    { watch: [queryValue] },
  )
}
