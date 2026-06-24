/**
 * 百科浏览 / 图鉴 / 检索共用：在首页策展五种花之上，补充分组与 SRS §7.5 占位字段。
 * 未录入的图鉴维度在 UI 中以「暂缺」展示；OpenAPI 就绪后由 DTO 替换。
 */
import { FEATURED_FLORIOGRAPHY, type FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'

export const CATALOG_FIELD_MISSING = '暂缺'

/** 百科顶栏 chips：按栽培温度意向分组（占位维度，非正式 taxonomy） */
export type BrowseThermalGroup = 'all' | 'cool' | 'warm'

export interface CuratedCatalogRecord extends FeaturedFloriographyEntry {
  browseThermal: BrowseThermalGroup
  /** SRS §7.5.1 `bloom_season_tags` 子集；空数组表示花期筛选用「暂缺」 */
  bloomSeasonTags: readonly string[]
  /** SRS §7.5.2 `plant_habit` 单选占位；`null` → 界面显示暂缺 */
  plantHabit: string | null
}

const [p0, p1, p2, p3, p4] = FEATURED_FLORIOGRAPHY

export const CURATED_CATALOG: CuratedCatalogRecord[] = [
  {
    ...p0,
    browseThermal: 'cool',
    bloomSeasonTags: ['春', '冬'],
    plantHabit: '草本',
  },
  {
    ...p1,
    browseThermal: 'warm',
    bloomSeasonTags: ['夏', '秋'],
    plantHabit: '草本',
  },
  {
    ...p2,
    browseThermal: 'cool',
    bloomSeasonTags: ['冬', '春'],
    plantHabit: '球根／鳞茎类',
  },
  {
    ...p3,
    browseThermal: 'cool',
    bloomSeasonTags: ['春', '夏'],
    plantHabit: '草本',
  },
  {
    ...p4,
    browseThermal: 'warm',
    bloomSeasonTags: ['春', '夏'],
    plantHabit: null,
  },
]

/** SRS §7.5.1 允许值（用于图鉴筛选 UI，与文档一致） */
export const BLOOM_SEASON_OPTIONS = ['春', '夏', '秋', '冬', '全年', '多季'] as const

/** 图鉴：生活型筛选（单选） */
export const PLANT_HABIT_FILTER_OPTIONS = [
  '草本',
  '亚灌木',
  '灌木',
  '乔木',
  '藤本',
  '宿根草本',
  '球根／鳞茎类',
  '水生',
  '其他',
  '不确定',
] as const

export const LEAF_TEXTURE_FILTER_OPTIONS = [
  '皮革质',
  '纸质',
  '蜡质',
  '肉质',
  '膜质',
  '毛茸',
  '其他',
  '不确定',
] as const

export const LEAF_PERSISTENCE_FILTER_OPTIONS = [
  '常绿',
  '落叶',
  '半常绿',
  '不确定',
] as const

export const DISPLAY_ROLE_FILTER_OPTIONS = [
  '观花',
  '观叶',
  '观果',
  '观茎',
  '多肉',
  '攀援',
  '地被',
  '芳香',
  '不确定',
] as const

export function queryParamStr(value: unknown): string | undefined {
  if (typeof value === 'string' && value.trim())
    return value.trim()
  if (Array.isArray(value) && typeof value[0] === 'string' && value[0].trim())
    return value[0].trim()
  return undefined
}
