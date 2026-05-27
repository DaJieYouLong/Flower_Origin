import { queryParamList } from '~/constants/atlas-api'
import { queryParamStr } from '~/constants/curated-catalog'

/** 图鉴/搜索共用的结构化筛选 query 序列化（契约矩阵 §4.3 / §4.4）。 */
export type AtlasFilterQuery = {
  bloom_season?: string[]
  plant_habit?: string
  bloom_month_start?: number
  bloom_month_end?: number
  leaf_phylotaxy?: string
  leaf_shape_simple?: string
  inflorescence_type?: string
  flower_symmetry?: string
  flower_colors?: string[]
}

export function appendAtlasFilterParams(params: URLSearchParams, filters: AtlasFilterQuery) {
  for (const season of filters.bloom_season ?? [])
    params.append('bloom_season', season)
  if (filters.plant_habit)
    params.set('plant_habit', filters.plant_habit)
  if (filters.bloom_month_start !== undefined)
    params.set('bloom_month_start', String(filters.bloom_month_start))
  if (filters.bloom_month_end !== undefined)
    params.set('bloom_month_end', String(filters.bloom_month_end))
  if (filters.leaf_phylotaxy)
    params.set('leaf_phylotaxy', filters.leaf_phylotaxy)
  if (filters.leaf_shape_simple)
    params.set('leaf_shape_simple', filters.leaf_shape_simple)
  if (filters.inflorescence_type)
    params.set('inflorescence_type', filters.inflorescence_type)
  if (filters.flower_symmetry)
    params.set('flower_symmetry', filters.flower_symmetry)
  for (const color of filters.flower_colors ?? [])
    params.append('flower_colors', color)
}

function parseOptionalInt(raw: string | undefined): number | undefined {
  if (!raw)
    return undefined
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) ? n : undefined
}

export function parseAtlasFilterQuery(routeQuery: Record<string, unknown>): AtlasFilterQuery {
  const bloom_season = queryParamList(routeQuery.bloom_season)
  const flower_colors = queryParamList(routeQuery.flower_colors)
  const plant_habit = queryParamStr(routeQuery.plant_habit)
  const bloom_month_start = parseOptionalInt(queryParamStr(routeQuery.bloom_month_start))
  const bloom_month_end = parseOptionalInt(queryParamStr(routeQuery.bloom_month_end))
  const leaf_phylotaxy = queryParamStr(routeQuery.leaf_phylotaxy)
  const leaf_shape_simple = queryParamStr(routeQuery.leaf_shape_simple)
  const inflorescence_type = queryParamStr(routeQuery.inflorescence_type)
  const flower_symmetry = queryParamStr(routeQuery.flower_symmetry)

  return {
    ...(bloom_season.length ? { bloom_season } : {}),
    ...(flower_colors.length ? { flower_colors } : {}),
    ...(plant_habit ? { plant_habit } : {}),
    ...(bloom_month_start !== undefined ? { bloom_month_start } : {}),
    ...(bloom_month_end !== undefined ? { bloom_month_end } : {}),
    ...(leaf_phylotaxy ? { leaf_phylotaxy } : {}),
    ...(leaf_shape_simple ? { leaf_shape_simple } : {}),
    ...(inflorescence_type ? { inflorescence_type } : {}),
    ...(flower_symmetry ? { flower_symmetry } : {}),
  }
}

export function appendAtlasFilterLocationQuery(query: Record<string, string | string[]>, filters: AtlasFilterQuery) {
  if (filters.bloom_season?.length)
    query.bloom_season = filters.bloom_season.length === 1 ? filters.bloom_season[0]! : [...filters.bloom_season]
  if (filters.plant_habit)
    query.plant_habit = filters.plant_habit
  if (filters.bloom_month_start !== undefined)
    query.bloom_month_start = String(filters.bloom_month_start)
  if (filters.bloom_month_end !== undefined)
    query.bloom_month_end = String(filters.bloom_month_end)
  if (filters.leaf_phylotaxy)
    query.leaf_phylotaxy = filters.leaf_phylotaxy
  if (filters.leaf_shape_simple)
    query.leaf_shape_simple = filters.leaf_shape_simple
  if (filters.inflorescence_type)
    query.inflorescence_type = filters.inflorescence_type
  if (filters.flower_symmetry)
    query.flower_symmetry = filters.flower_symmetry
  if (filters.flower_colors?.length)
    query.flower_colors = filters.flower_colors.length === 1 ? filters.flower_colors[0]! : [...filters.flower_colors]
}
