import { computed, type MaybeRefOrGetter, toValue } from 'vue'
import type { ArticleDetail } from '~/types/api'

const EDUCATIONAL_DISCLAIMER =
  '本站条目仅供一般花卉科普参考，不构成植保处方或医疗健康建议。'

/**
 * docs/frontend/前端-技术实施要点.md §9.3 — 条目 JSON-LD（schema.org Article）。
 */
export function useArticleJsonLd(payload: {
  article: MaybeRefOrGetter<ArticleDetail | null | undefined>
  slug: MaybeRefOrGetter<string>
}) {
  const config = useRuntimeConfig()
  const siteUrl = computed(() =>
    typeof config.public.siteUrl === 'string' ? config.public.siteUrl.replace(/\/$/, '') : '',
  )

  const jsonLd = computed(() => {
    const article = toValue(payload.article)
    const slug = toValue(payload.slug)
    if (!article)
      return null

    const pageUrl = `${siteUrl.value}/p/${slug}`
    const description = (
      article.summary_zh?.trim()
      || `${article.title_zh} — ${EDUCATIONAL_DISCLAIMER}`
    ).slice(0, 320)

    const data: Record<string, unknown> = {
      '@context': 'https://schema.org',
      '@type': 'Article',
      headline: article.title_zh,
      description,
      datePublished: article.created_at,
      dateModified: article.updated_at,
      mainEntityOfPage: {
        '@type': 'WebPage',
        '@id': pageUrl,
      },
      author: {
        '@type': 'Organization',
        name: '花卉百科',
      },
      publisher: {
        '@type': 'Organization',
        name: '花卉百科',
      },
      inLanguage: 'zh-CN',
      isAccessibleForFree: true,
    }

    if (article.scientific_name?.trim())
      data.alternativeHeadline = article.scientific_name.trim()

    if (article.cover_url?.trim())
      data.image = [article.cover_url.trim()]

    return data
  })

  useHead({
    script: computed(() => {
      if (!jsonLd.value)
        return []
      return [{
        type: 'application/ld+json',
        key: 'article-jsonld',
        innerHTML: JSON.stringify(jsonLd.value),
      }]
    }),
  })
}
