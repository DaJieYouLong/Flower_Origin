/**
 * docs/frontend/前端-技术实施要点.md §9 — 最小封装；`title/description` 支持 Ref/Getter/string。
 */
import { computed, type MaybeRefOrGetter, toValue } from 'vue'

export function useSiteSeo(payload: {
  title: MaybeRefOrGetter<string>
  description?: MaybeRefOrGetter<string | undefined>
  canonicalPath?: MaybeRefOrGetter<string | undefined>
  ogType?: 'website' | 'article'
  ogImage?: MaybeRefOrGetter<string | undefined>
  robots?: MaybeRefOrGetter<string | undefined>
}) {
  const route = useRoute()
  const config = useRuntimeConfig()

  const siteUrl = computed(() =>
    typeof config.public.siteUrl === 'string' ? config.public.siteUrl.replace(/\/$/, '') : '',
  )
  const canonicalHref = computed(() => {
    const path =
      payload.canonicalPath !== undefined ? toValue(payload.canonicalPath) : route.path.split('?')[0]
    const safePath = path ?? route.path.split('?')[0]
    return `${siteUrl.value}${safePath}`
  })

  const title = computed(() => toValue(payload.title))
  const description = computed(() => (payload.description !== undefined ? toValue(payload.description) : undefined))
  const ogImage = computed(() => (payload.ogImage !== undefined ? toValue(payload.ogImage) : undefined))
  const robots = computed(() => (payload.robots !== undefined ? toValue(payload.robots) : undefined))

  useSeoMeta({
    title: () => `${title.value} – 花卉百科`,
    description,
    robots,
    ogTitle: title,
    ogDescription: description,
    ogType: payload.ogType ?? 'website',
    ogUrl: canonicalHref,
    ogImage,
  })

  useHead({
    link: [{ rel: 'canonical', href: canonicalHref }],
  })
}
