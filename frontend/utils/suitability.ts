import type { ArticleCare } from '~/constants/article-care'
import type { TagSummary } from '~/constants/browse-api'
import {
  type ChinaProvince,
  PROVINCE_CLIMATE,
  type ClimateBand,
} from '~/constants/china-regions'

export type SuitabilityLevel = 'good' | 'caution' | 'unknown'

export type SuitabilityResult = {
  level: SuitabilityLevel
  label: '较适合' | '需注意' | '数据不足'
}

function tagSlugs(tags: TagSummary[] | undefined): string[] {
  return (tags ?? []).map((t) => t.slug)
}

function careText(care: ArticleCare | null | undefined): string {
  if (!care)
    return ''
  return [
    care.temperature_note,
    care.hardiness_zone,
    care.light,
    care.watering,
  ]
    .filter(Boolean)
    .join(' ')
}

function prefersCool(tags: string[], careNote: string): boolean {
  return tags.includes('cool-climate')
    || /冷凉|耐寒|防寒|越冬|覆土/.test(careNote)
}

function prefersWarm(tags: string[], careNote: string): boolean {
  return /喜暖|热带|高温|夏季/.test(careNote) && !prefersCool(tags, careNote)
}

function bandNeedsWinterProtection(band: ClimateBand): boolean {
  return band === 'cold' || band === 'temperate'
}

/**
 * 本地适生徽章（FR-SUITABILITY-01）：基于省份气候带 + 标签 + care 摘要。
 * 未设置省份时返回 null（列表不展示）。
 */
export function assessSuitability(input: {
  province: ChinaProvince | null | undefined
  tags?: TagSummary[]
  care?: ArticleCare | null
}): SuitabilityResult | null {
  const province = input.province
  if (!province)
    return null

  const band = PROVINCE_CLIMATE[province]
  if (!band)
    return { level: 'unknown', label: '数据不足' }

  const tags = tagSlugs(input.tags)
  const note = careText(input.care)
  const hasCare = note.length > 0
  const hasTags = tags.length > 0

  if (!hasCare && !hasTags)
    return { level: 'unknown', label: '数据不足' }

  if (tags.includes('aquatic') && (band === 'plateau' || band === 'cold')) {
    return { level: 'caution', label: '需注意' }
  }

  const coolPlant = prefersCool(tags, note)
  const warmPlant = prefersWarm(tags, note)

  if (coolPlant) {
    if (band === 'cold' || band === 'temperate')
      return { level: 'good', label: '较适合' }
    if (band === 'tropical' || band === 'warm')
      return { level: 'caution', label: '需注意' }
  }

  if (warmPlant) {
    if (band === 'warm' || band === 'tropical' || band === 'subtropical')
      return { level: 'good', label: '较适合' }
    if (band === 'cold')
      return { level: 'caution', label: '需注意' }
  }

  if (/越冬|防寒/.test(note) && bandNeedsWinterProtection(band))
    return { level: 'caution', label: '需注意' }

  if (hasCare || hasTags)
    return { level: 'good', label: '较适合' }

  return { level: 'unknown', label: '数据不足' }
}
