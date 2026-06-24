import type {
  HomeFeaturedChapter,
  HomeFeaturedPublicResponse,
} from '~/types/home-featured'
import { mapHomeFeaturedPublic } from '~/types/home-featured'
import { FEATURED_FLORIOGRAPHY } from '~/constants/home-featured-floriography'

const DEFAULT_FALLBACK =
  'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

function mapLegacyMockToChapter(): HomeFeaturedChapter[] {
  return FEATURED_FLORIOGRAPHY.map((entry) => ({
    slug: entry.slug,
    epigraph: null,
    displayName: entry.commonName,
    floriography: entry.floriography,
    whisper: null,
    persona: entry.introversion,
    habitWhisper: entry.coreHabit,
    regionWhisper: entry.regionTip,
    ctaLabel: '阅读条目',
    coverPhoto: entry.coverPhoto,
    coverFallback: entry.coverFallback || DEFAULT_FALLBACK,
    coverFocalPoint: 'center',
    coverAlt: entry.commonName,
  }))
}

export function useHomeFeaturedChapters() {
  const api = useApiFetch()

  return useAsyncData(
    'home-featured',
    async (): Promise<HomeFeaturedChapter[]> => {
      try {
        const res = await api<HomeFeaturedPublicResponse>('/api/v1/home/featured')
        if (res.items?.length) {
          return res.items.map(mapHomeFeaturedPublic)
        }
      } catch {
        // 开发或未迁移时回落 mock
      }
      return mapLegacyMockToChapter()
    },
    { default: () => mapLegacyMockToChapter() },
  )
}
