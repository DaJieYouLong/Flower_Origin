/** 首页全屏章节 — 与 GET /api/v1/home/featured 公共 DTO 对齐 */

export type HomeFeaturedSlotPublic = {
  slug: string
  article_id: string
  sort_order: number
  display_name_zh: string
  epigraph_zh?: string | null
  floriography_zh?: string | null
  whisper_zh?: string | null
  persona_zh?: string | null
  habit_whisper_zh?: string | null
  region_whisper_zh?: string | null
  cta_label_zh: string
  cover_url?: string | null
  cover_alt_zh: string
  cover_fallback_css: string
  cover_focal_point: string
}

export type HomeFeaturedPublicResponse = {
  items: HomeFeaturedSlotPublic[]
}

/** 组件消费的结构（camelCase） */
export type HomeFeaturedChapter = {
  slug: string
  epigraph?: string | null
  displayName: string
  floriography?: string | null
  whisper?: string | null
  persona?: string | null
  habitWhisper?: string | null
  regionWhisper?: string | null
  ctaLabel: string
  coverPhoto?: string | null
  coverFallback: string
  coverFocalPoint: string
  coverAlt: string
}

export type HomeFeaturedSlotUpsert = {
  id?: string | null
  article_id: string
  sort_order: number
  is_enabled: boolean
  display_name_zh?: string | null
  epigraph_zh?: string | null
  floriography_zh?: string | null
  whisper_zh?: string | null
  persona_zh?: string | null
  habit_whisper_zh?: string | null
  region_whisper_zh?: string | null
  cta_label_zh?: string | null
  cover_object_key?: string | null
  cover_alt_zh?: string | null
  cover_fallback_css?: string | null
  cover_focal_point?: string
}

export type HomeFeaturedSlotAdmin = HomeFeaturedSlotUpsert & {
  id: string
  article_slug: string
  article_title_zh: string
  article_status: string
  created_at: string
  updated_at: string
}

const DEFAULT_FALLBACK =
  'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

export function mapHomeFeaturedPublic(item: HomeFeaturedSlotPublic): HomeFeaturedChapter {
  return {
    slug: item.slug,
    epigraph: item.epigraph_zh,
    displayName: item.display_name_zh,
    floriography: item.floriography_zh,
    whisper: item.whisper_zh,
    persona: item.persona_zh,
    habitWhisper: item.habit_whisper_zh,
    regionWhisper: item.region_whisper_zh,
    ctaLabel: item.cta_label_zh?.trim() || '阅读条目',
    coverPhoto: item.cover_url,
    coverFallback: item.cover_fallback_css?.trim() || DEFAULT_FALLBACK,
    coverFocalPoint: item.cover_focal_point?.trim() || 'center',
    coverAlt: item.cover_alt_zh?.trim() || item.display_name_zh,
  }
}

export function emptyHomeFeaturedSlot(sortOrder: number): HomeFeaturedSlotUpsert {
  return {
    article_id: '',
    sort_order: sortOrder,
    is_enabled: true,
    cover_focal_point: 'center',
    cover_fallback_css: DEFAULT_FALLBACK,
  }
}
