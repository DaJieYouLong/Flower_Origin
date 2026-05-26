/** M2 API 种子条目：与 backend/scripts/seed_m2_browse.py slug 对齐，供条目页 Hero 策展兜底。 */

import type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'

const DEFAULT_FALLBACK = 'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

export const M2_DEMO_ENTRIES: readonly FeaturedFloriographyEntry[] = [
  {
    slug: 'demo-lian',
    commonName: '莲',
    coreHabit: '多年生水生，喜全日照。',
    regionTip: '全国 pond / 缸栽；北方越冬需防护。',
    floriography: '高洁、出淤泥而不染。',
    introversion: 'M2 API 联调示例条目，正文与来源见百科 Tab。',
    coverPhoto: '/images/home-floriography/edelweiss.webp',
    coverFallback: DEFAULT_FALLBACK,
    coverHueRotateDeg: 120,
  },
  {
    slug: 'demo-chrysanthemum',
    commonName: '菊',
    coreHabit: '喜阳，秋季代表花卉。',
    regionTip: '全国各地庭院与切花栽培。',
    floriography: '高洁、长寿。',
    introversion: 'M2 API 联调示例条目。',
    coverPhoto: '/images/home-floriography/gypsophila.webp',
    coverFallback: DEFAULT_FALLBACK,
  },
  {
    slug: 'demo-hosta',
    commonName: '玉簪',
    coreHabit: '耐阴宿根草本。',
    regionTip: '北向或林下栽培。',
    floriography: '纯洁、高雅。',
    introversion: 'M2 API 联调示例条目。',
    coverPhoto: '/images/home-floriography/eranthis.webp',
    coverFallback: DEFAULT_FALLBACK,
  },
  {
    slug: 'demo-mint',
    commonName: '薄荷',
    coreHabit: '芳香草本，易繁殖。',
    regionTip: '盆栽或料理点缀。',
    floriography: '清新、活力。',
    introversion: 'M2 API 联调示例条目。',
    coverPhoto: '/images/home-floriography/nigella.webp',
    coverFallback: DEFAULT_FALLBACK,
  },
] as const

export const M2_DEMO_SLUGS = M2_DEMO_ENTRIES.map((e) => e.slug)
