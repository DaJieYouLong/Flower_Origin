import { queryParamList } from '~/constants/atlas-api'
import { queryParamStr, BLOOM_SEASON_OPTIONS, PLANT_HABIT_FILTER_OPTIONS, CATALOG_FIELD_MISSING } from '~/constants/curated-catalog'
import type { AtlasListQuery } from '~/types/api'

const DEFAULT_PAGE_SIZE = 20

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

export function useAtlasQuery() {
  const route = useRoute()

  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))

  const bloomSeason = computed(() => {
    const values = queryParamList(route.query.bloom_season)
    return values.filter((v): v is (typeof BLOOM_SEASON_OPTIONS)[number] =>
      (BLOOM_SEASON_OPTIONS as readonly string[]).includes(v),
    )
  })

  const plantHabit = computed(() => {
    const raw = queryParamStr(route.query.plant_habit)
    return raw && (PLANT_HABIT_FILTER_OPTIONS as readonly string[]).includes(raw)
      ? raw
      : undefined
  })

  const listQuery = computed((): AtlasListQuery => ({
    page: page.value,
    page_size: pageSize.value,
    ...(bloomSeason.value.length ? { bloom_season: [...bloomSeason.value] } : {}),
    ...(plantHabit.value ? { plant_habit: plantHabit.value } : {}),
  }))

  const hasActiveFilters = computed(() =>
    bloomSeason.value.length > 0 || !!plantHabit.value,
  )

  function buildAtlasLocation(overrides: Partial<AtlasListQuery> = {}) {
    const merged: AtlasListQuery = {
      ...listQuery.value,
      ...overrides,
    }
    const query: Record<string, string | string[]> = {}
    if (merged.page > 1)
      query.page = String(merged.page)
    if (merged.page_size !== DEFAULT_PAGE_SIZE)
      query.page_size = String(merged.page_size)
    if (merged.bloom_season?.length)
      query.bloom_season = merged.bloom_season.length === 1 ? merged.bloom_season[0]! : [...merged.bloom_season]
    if (merged.plant_habit)
      query.plant_habit = merged.plant_habit
    return { path: '/atlas' as const, query }
  }

  return {
    page,
    pageSize,
    bloomSeason,
    plantHabit,
    listQuery,
    hasActiveFilters,
    buildAtlasLocation,
  }
}
