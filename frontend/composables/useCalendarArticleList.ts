import type { CalendarListQuery, PaginatedCalendarArticles } from '~/constants/calendar-api'

function serializeCalendarQuery(query: CalendarListQuery) {
  const params = new URLSearchParams()
  params.set('page', String(query.page))
  params.set('page_size', String(query.page_size))
  if (query.season)
    params.set('season', query.season)
  else if (query.month !== undefined)
    params.set('month', String(query.month))
  return params.toString()
}

export function useCalendarArticleList(query: MaybeRefOrGetter<CalendarListQuery>) {
  const api = useApiFetch()
  const queryValue = computed(() => toValue(query))

  return useAsyncData(
    () => `calendar-list:${serializeCalendarQuery(queryValue.value)}`,
    () => api<PaginatedCalendarArticles>(`/api/v1/calendar/articles?${serializeCalendarQuery(queryValue.value)}`),
    { watch: [queryValue] },
  )
}
