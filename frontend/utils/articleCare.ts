import type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'
import { FIELD_MISSING_HINT } from '~/constants/entry-mock'

import type { ArticleCare } from '~/constants/article-care'

export type CareDisplayRow = {
  label: string
  text: string
  filled: boolean
}

function pickText(value: string | null | undefined): string | null {
  const trimmed = value?.trim()
  return trimmed ? trimmed : null
}

function joinParts(parts: Array<string | null | undefined>, separator = '；'): string | null {
  const items = parts.map((part) => pickText(part)).filter((part): part is string => !!part)
  return items.length ? items.join(separator) : null
}

function row(label: string, text: string | null, fallback = FIELD_MISSING_HINT): CareDisplayRow {
  return {
    label,
    text: text ?? fallback,
    filled: !!text,
  }
}

/** 条目页 Care Tab：API care 优先，mock 策展字段作补充。 */
export function buildCareDisplayRows(
  care: ArticleCare | null | undefined,
  mockEntry?: FeaturedFloriographyEntry,
): CareDisplayRow[] {
  const soilBlock = joinParts([care?.soil, care?.fertilizer_note ? `施肥：${care.fertilizer_note}` : null])
  const climateBlock = joinParts([
    care?.hardiness_zone ? `耐寒区 ${care.hardiness_zone}` : null,
    care?.temperature_note,
  ])

  return [
    row('核心习性', pickText(mockEntry?.coreHabit)),
    row('分布与栽培区域', pickText(mockEntry?.regionTip)),
    row('浇水与空气湿度', pickText(care?.watering)),
    row('光照与遮阳', pickText(care?.light)),
    row('基质、施肥与换盆', soilBlock),
    row('越冬、越夏与通风', climateBlock),
    row('繁殖方式', null),
    row('常见病虫害与安全提示', pickText(care?.toxicity_note)),
  ]
}

export function careHasApiContent(care: ArticleCare | null | undefined): boolean {
  if (!care)
    return false
  return Boolean(
    pickText(care.light)
    || pickText(care.watering)
    || pickText(care.soil)
    || pickText(care.hardiness_zone)
    || pickText(care.temperature_note)
    || pickText(care.fertilizer_note)
    || pickText(care.toxicity_note),
  )
}
