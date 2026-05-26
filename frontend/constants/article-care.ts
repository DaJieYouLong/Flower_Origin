/** 与 backend CareSummary / articles.care JSONB 对齐（§3.6.3） */
export type ArticleCare = {
  light?: string | null
  watering?: string | null
  soil?: string | null
  hardiness_zone?: string | null
  temperature_note?: string | null
  fertilizer_note?: string | null
  toxicity_note?: string | null
}
