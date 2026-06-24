/** 与 backend CareSummary / articles.care JSONB 对齐（§3.6.3） */
export type ArticleCare = {
  light?: string | null
  watering?: string | null
  soil?: string | null
  hardiness_zone?: string | null
  temperature_note?: string | null
  fertilizer_note?: string | null
  toxicity_note?: string | null
  propagation_note?: string | null
  distribution_note?: string | null
  ventilation_note?: string | null
  pest_disease_note?: string | null
}
