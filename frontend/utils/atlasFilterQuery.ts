import { queryParamList } from '~/constants/atlas-api'
import { queryParamStr } from '~/constants/curated-catalog'

/** 图鉴 morphology 筛选（不含花期，见 calendar-api） */
export type AtlasFilterQuery = {
  plant_habit?: string
  leaf_phylotaxy?: string
  leaf_shape_simple?: string
  leaf_texture?: string
  leaf_persistence?: string
  inflorescence_type?: string
  flower_symmetry?: string
  flower_colors?: string[]
  display_roles?: string[]
}

export function appendAtlasFilterParams(params: URLSearchParams, filters: AtlasFilterQuery) {
  if (filters.plant_habit)
    params.set('plant_habit', filters.plant_habit)
  if (filters.leaf_phylotaxy)
    params.set('leaf_phylotaxy', filters.leaf_phylotaxy)
  if (filters.leaf_shape_simple)
    params.set('leaf_shape_simple', filters.leaf_shape_simple)
  if (filters.leaf_texture)
    params.set('leaf_texture', filters.leaf_texture)
  if (filters.leaf_persistence)
    params.set('leaf_persistence', filters.leaf_persistence)
  if (filters.inflorescence_type)
    params.set('inflorescence_type', filters.inflorescence_type)
  if (filters.flower_symmetry)
    params.set('flower_symmetry', filters.flower_symmetry)
  for (const color of filters.flower_colors ?? [])
    params.append('flower_colors', color)
  for (const role of filters.display_roles ?? [])
    params.append('display_roles', role)
}

export function parseAtlasFilterQuery(routeQuery: Record<string, unknown>): AtlasFilterQuery {
  const flower_colors = queryParamList(routeQuery.flower_colors)
  const display_roles = queryParamList(routeQuery.display_roles)
  const plant_habit = queryParamStr(routeQuery.plant_habit)
  const leaf_phylotaxy = queryParamStr(routeQuery.leaf_phylotaxy)
  const leaf_shape_simple = queryParamStr(routeQuery.leaf_shape_simple)
  const leaf_texture = queryParamStr(routeQuery.leaf_texture)
  const leaf_persistence = queryParamStr(routeQuery.leaf_persistence)
  const inflorescence_type = queryParamStr(routeQuery.inflorescence_type)
  const flower_symmetry = queryParamStr(routeQuery.flower_symmetry)

  return {
    ...(plant_habit ? { plant_habit } : {}),
    ...(leaf_phylotaxy ? { leaf_phylotaxy } : {}),
    ...(leaf_shape_simple ? { leaf_shape_simple } : {}),
    ...(leaf_texture ? { leaf_texture } : {}),
    ...(leaf_persistence ? { leaf_persistence } : {}),
    ...(inflorescence_type ? { inflorescence_type } : {}),
    ...(flower_symmetry ? { flower_symmetry } : {}),
    ...(flower_colors.length ? { flower_colors } : {}),
    ...(display_roles.length ? { display_roles } : {}),
  }
}

export function appendAtlasFilterLocationQuery(query: Record<string, string | string[]>, filters: AtlasFilterQuery) {
  if (filters.plant_habit)
    query.plant_habit = filters.plant_habit
  if (filters.leaf_phylotaxy)
    query.leaf_phylotaxy = filters.leaf_phylotaxy
  if (filters.leaf_shape_simple)
    query.leaf_shape_simple = filters.leaf_shape_simple
  if (filters.leaf_texture)
    query.leaf_texture = filters.leaf_texture
  if (filters.leaf_persistence)
    query.leaf_persistence = filters.leaf_persistence
  if (filters.inflorescence_type)
    query.inflorescence_type = filters.inflorescence_type
  if (filters.flower_symmetry)
    query.flower_symmetry = filters.flower_symmetry
  if (filters.flower_colors?.length)
    query.flower_colors = filters.flower_colors.length === 1 ? filters.flower_colors[0]! : [...filters.flower_colors]
  if (filters.display_roles?.length)
    query.display_roles = filters.display_roles.length === 1 ? filters.display_roles[0]! : [...filters.display_roles]
}
