import { queryParamList } from '~/constants/atlas-api'
import {
  DISPLAY_ROLE_FILTER_OPTIONS,
  LEAF_PERSISTENCE_FILTER_OPTIONS,
  LEAF_TEXTURE_FILTER_OPTIONS,
  PLANT_HABIT_FILTER_OPTIONS,
  queryParamStr,
} from '~/constants/curated-catalog'
import type { AtlasListQuery } from '~/types/api'
import { appendAtlasFilterLocationQuery, parseAtlasFilterQuery } from '~/utils/atlasFilterQuery'

const DEFAULT_PAGE_SIZE = 20

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

function pickEnum<T extends readonly string[]>(raw: string | undefined, options: T): T[number] | undefined {
  return raw && (options as readonly string[]).includes(raw) ? raw as T[number] : undefined
}

export function useAtlasQuery() {
  const route = useRoute()

  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))
  const atlasFilters = computed(() => parseAtlasFilterQuery(route.query as Record<string, unknown>))

  const plantHabit = computed(() => pickEnum(atlasFilters.value.plant_habit, PLANT_HABIT_FILTER_OPTIONS))
  const leafTexture = computed(() => pickEnum(atlasFilters.value.leaf_texture, LEAF_TEXTURE_FILTER_OPTIONS))
  const leafPersistence = computed(() => pickEnum(atlasFilters.value.leaf_persistence, LEAF_PERSISTENCE_FILTER_OPTIONS))

  const listQuery = computed((): AtlasListQuery => ({
    page: page.value,
    page_size: pageSize.value,
    ...atlasFilters.value,
  }))

  const hasActiveFilters = computed(() => Object.keys(atlasFilters.value).length > 0)

  function buildAtlasLocation(overrides: Partial<AtlasListQuery> = {}) {
    const merged: AtlasListQuery = { ...listQuery.value, ...overrides, page: overrides.page ?? 1 }
    const query: Record<string, string | string[]> = {}
    if (merged.page > 1)
      query.page = String(merged.page)
    if (merged.page_size !== DEFAULT_PAGE_SIZE)
      query.page_size = String(merged.page_size)
    appendAtlasFilterLocationQuery(query, merged)
    return { path: '/atlas' as const, query }
  }

  return {
    page,
    pageSize,
    plantHabit,
    leafTexture,
    leafPersistence,
    atlasFilters,
    listQuery,
    hasActiveFilters,
    buildAtlasLocation,
    displayRoleOptions: DISPLAY_ROLE_FILTER_OPTIONS,
    leafTextureOptions: LEAF_TEXTURE_FILTER_OPTIONS,
    leafPersistenceOptions: LEAF_PERSISTENCE_FILTER_OPTIONS,
    plantHabitOptions: PLANT_HABIT_FILTER_OPTIONS,
  }
}
