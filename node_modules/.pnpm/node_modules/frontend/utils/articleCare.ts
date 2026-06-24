import type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'
import { FIELD_MISSING_HINT } from '~/constants/entry-mock'

import type { ArticleCare } from '~/constants/article-care'

export type CareDisplayRow = {
  label: string
  text: string
  filled: boolean
}

function pickText(value: string | null | undefined): string | null {
  const trimmed = sanitizeCareDisplayText(value)
  return trimmed ? trimmed : null
}

/** 去掉 API care 中偶发的 Markdown 标题、合成段落重复等脏数据 */
export function sanitizeCareDisplayText(value: string | null | undefined): string | null {
  if (!value?.trim())
    return null
  let text = value.trim()
  text = text.replace(/^#{1,6}\s*/gm, '')
  text = text.replace(/^>\s*/gm, '')
  text = text.replace(/\*\*([^*]+)\*\*/g, '$1')
  text = text.replace(
    /^(识别要点|分布与生态|栽培与应用|补充说明|文化与象征)\s+/g,
    '',
  )
  text = text.replace(/\s+/g, ' ').trim()

  const careLabels = ['光照：', '浇水：', '基质：', '繁殖：', '越冬越夏：', '施肥：']
  const labelHits = careLabels.filter(label => text.includes(label)).length
  if (labelHits >= 2)
    return null

  return text || null
}

function extractCareLabel(text: string, label: string): string | null {
  const re = new RegExp(`${label}[：:]\\s*([^；]+)`)
  const match = text.match(re)
  return match?.[1]?.trim() || null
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
  extras?: { plantHabit?: string | null },
): CareDisplayRow[] {
  const coreHabit = pickText(mockEntry?.coreHabit) ?? pickText(extras?.plantHabit)
  const soilBlock = joinParts([care?.soil, care?.fertilizer_note ? `施肥：${care.fertilizer_note}` : null])
  const climateBlock = joinParts([
    pickText(care?.hardiness_zone),
    pickText(care?.temperature_note),
    pickText(care?.ventilation_note)
      ?? (care?.ventilation_note ? extractCareLabel(care.ventilation_note, '越冬越夏') : null),
  ])
  const propagation = pickText(care?.propagation_note)
    ?? (care?.propagation_note ? extractCareLabel(care.propagation_note, '繁殖') : null)
  const distribution = pickText(care?.distribution_note)
    ?? pickText(mockEntry?.regionTip)
  const safetyBlock = joinParts([pickText(care?.pest_disease_note), pickText(care?.toxicity_note)])

  return [
    row('核心习性', coreHabit),
    row('分布与栽培区域', distribution),
    row('浇水与空气湿度', pickText(care?.watering)),
    row('光照与遮阳', pickText(care?.light)),
    row('基质、施肥与换盆', soilBlock),
    row('越冬、越夏与通风', climateBlock),
    row('繁殖方式', propagation),
    row('常见病虫害与安全提示', safetyBlock),
  ]
}

export function splitCareDisplayRows(rows: CareDisplayRow[]): {
  filled: CareDisplayRow[]
  missing: CareDisplayRow[]
} {
  const filled = rows.filter((row) => row.filled)
  const missing = rows.filter((row) => !row.filled)
  return { filled, missing }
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
    || pickText(care.toxicity_note)
    || pickText(care.propagation_note)
    || pickText(care.distribution_note)
    || pickText(care.ventilation_note)
    || pickText(care.pest_disease_note),
  )
}
