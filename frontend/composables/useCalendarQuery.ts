import type { CalendarListQuery, PaginatedCalendarArticles } from '~/constants/calendar-api'
import { CALENDAR_SEASONS, inferCurrentCalendarSeason } from '~/constants/calendar'
import { queryParamStr } from '~/constants/curated-catalog'

const DEFAULT_PAGE_SIZE = 24

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

function parseMonth(raw: string | undefined): number | undefined {
  if (!raw)
    return undefined
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n >= 1 && n <= 12 ? n : undefined
}

export function useCalendarQuery() {
  const route = useRoute()

  const season = computed(() => {
    const raw = queryParamStr(route.query.season)
    if (raw && (CALENDAR_SEASONS as readonly string[]).includes(raw))
      return raw as typeof CALENDAR_SEASONS[number]
    return undefined
  })

  const month = computed(() => {
    if (season.value)
      return undefined
    return parseMonth(queryParamStr(route.query.month)) ?? new Date().getMonth() + 1
  })

  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))

  const listQuery = computed((): CalendarListQuery => ({
    page: page.value,
    page_size: pageSize.value,
    ...(season.value ? { season: season.value } : { month: month.value }),
  }))

  function buildCalendarLocation(overrides: {
    season?: typeof CALENDAR_SEASONS[number] | undefined
    month?: number
    page?: number
  } = {}) {
    const query: Record<string, string> = {}
    const nextPage = overrides.page ?? 1
    if (nextPage > 1)
      query.page = String(nextPage)

    if (overrides.season !== undefined) {
      if (overrides.season)
        query.season = overrides.season
    }
    else if (overrides.month !== undefined) {
      query.month = String(overrides.month)
    }
    else if (season.value) {
      query.season = season.value
    }
    else {
      query.month = String(overrides.month ?? month.value ?? new Date().getMonth() + 1)
    }

    return { path: '/calendar' as const, query }
  }

  return {
    season,
    month,
    page,
    pageSize,
    listQuery,
    buildCalendarLocation,
    seasonOptions: CALENDAR_SEASONS,
    defaultSeason: inferCurrentCalendarSeason(),
  }
}
