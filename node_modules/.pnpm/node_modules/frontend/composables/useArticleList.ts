import type { BrowseListQuery, PaginatedArticles } from '~/types/api'
import { hydrationAwareAsyncDataOptions } from '~/utils/nuxtAsyncData'

function serializeBrowseQuery(query: BrowseListQuery) {
  const params = new URLSearchParams()
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  if (query.taxon_class)
    params.set('taxon_class', query.taxon_class)
  if (query.taxon_order)
    params.set('taxon_order', query.taxon_order)
  if (query.family)
    params.set('family', query.family)
  if (query.genus)
    params.set('genus', query.genus)
  if (query.topic)
    params.set('topic', query.topic)
  return params.toString()
}

function serializeFacetQuery(query: {
  taxon_class?: string
  taxon_order?: string
  family?: string
}) {
  const params = new URLSearchParams()
  if (query.taxon_class)
    params.set('taxon_class', query.taxon_class)
  if (query.taxon_order)
    params.set('taxon_order', query.taxon_order)
  if (query.family)
    params.set('family', query.family)
  return params.toString()
}

export function useArticleList(query: MaybeRefOrGetter<BrowseListQuery>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `browse-list:${serializeBrowseQuery(queryValue.value)}`,
    () => api<PaginatedArticles>(`/api/v1/browse/articles?${serializeBrowseQuery(queryValue.value)}`),
    hydrationAwareAsyncDataOptions([queryValue]),
  )
}

export function useBrowseTaxonomyFacets(query: MaybeRefOrGetter<{
  taxon_class?: string
  taxon_order?: string
  family?: string
}>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `browse-facets:${serializeFacetQuery(queryValue.value)}`,
    () => {
      const qs = serializeFacetQuery(queryValue.value)
      return api<import('~/constants/browse-api').BrowseTaxonomyFacets>(
        `/api/v1/browse/taxonomy/facets${qs ? `?${qs}` : ''}`,
      )
    },
    hydrationAwareAsyncDataOptions([queryValue]),
  )
}
