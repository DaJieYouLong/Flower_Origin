<template>
  <div class="catalog-page pb-20">
    <CatalogPageHeading title="对比" />

    <div
      v-if="pending"
      class="py-16 text-center text-sm text-ink-muted"
      role="status"
    >
      加载中…
    </div>

    <CatalogEmptyState
      v-else-if="!slugA && !slugB"
      title="尚未选择条目"
      description="在列表中点击「加入对比」"
    >
      <template #actions>
        <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/browse">
          百科浏览
        </NuxtLink>
        <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/atlas">
          图鉴
        </NuxtLink>
      </template>
    </CatalogEmptyState>

    <template v-else>
      <p v-if="loadErrors.length" class="rounded-lg bg-accent-warm/15 px-4 py-3 text-sm text-ink">
        {{ loadErrors.join('；') }}
      </p>

      <div
        class="grid gap-6"
        :class="articles.length === 2 ? 'lg:grid-cols-2' : 'max-w-xl'"
      >
        <article
          v-for="entry in articles"
          :key="entry.slug"
          class="rounded-2xl border border-edge bg-surface-elevated p-5 shadow-sm ring-1 ring-edge/60"
        >
          <div class="aspect-[5/3] overflow-hidden rounded-xl bg-surface-base">
            <img
              v-if="entry.cover"
              :src="entry.cover"
              :alt="entry.title"
              class="h-full w-full object-cover"
            >
            <div v-else class="flex h-full items-center justify-center text-sm text-ink-muted">
              暂无封面
            </div>
          </div>

          <h2 class="mt-4 text-xl font-semibold text-ink">
            <NuxtLink :to="`/p/${entry.slug}`" class="hover:text-primary">
              {{ entry.title }}
            </NuxtLink>
          </h2>
          <p class="mt-1 text-sm text-ink-muted">
            {{ entry.scientific || '学名暂缺' }}
          </p>
          <CatalogSuitabilityBadge class="mt-2" :tags="entry.tags" :care="entry.care" />

          <p class="mt-4 text-sm leading-relaxed text-ink-muted">
            {{ entry.summary || '暂无摘要' }}
          </p>

          <div v-if="entry.tagLabels.length" class="mt-3 flex flex-wrap gap-1.5">
            <span
              v-for="label in entry.tagLabels"
              :key="label"
              class="rounded-full bg-primary-muted/45 px-2 py-0.5 text-[11px] font-medium"
            >
              {{ label }}
            </span>
          </div>

          <dl class="mt-5 space-y-2 border-t border-edge pt-4 text-sm">
            <div v-for="row in entry.careRows" :key="row.label" class="grid gap-1 sm:grid-cols-[7rem_1fr]">
              <dt class="text-ink-muted">{{ row.label }}</dt>
              <dd :class="row.filled ? 'text-ink' : 'italic text-ink-muted'">{{ row.text }}</dd>
            </div>
          </dl>

          <dl class="mt-4 space-y-2 border-t border-edge pt-4 text-sm">
            <div class="grid gap-1 sm:grid-cols-[7rem_1fr]">
              <dt class="text-ink-muted">花期标签</dt>
              <dd class="text-ink">
                {{ entry.bloomSeasons.length ? entry.bloomSeasons.join('、') : '暂缺' }}
              </dd>
            </div>
            <div class="grid gap-1 sm:grid-cols-[7rem_1fr]">
              <dt class="text-ink-muted">生活型</dt>
              <dd class="text-ink">{{ entry.plantHabit || '暂缺' }}</dd>
            </div>
          </dl>

          <div v-if="entry.atlasThumbs.length" class="mt-5 border-t border-edge pt-4">
            <p class="catalog-section-label">
              图鉴
            </p>
            <div class="mt-3 flex flex-wrap gap-2">
              <img
                v-for="img in entry.atlasThumbs"
                :key="img.id"
                :src="img.public_url!"
                :alt="img.caption || entry.title"
                width="72"
                height="72"
                loading="lazy"
                class="h-[4.5rem] w-[4.5rem] rounded-lg object-cover ring-1 ring-edge"
              >
            </div>
          </div>
        </article>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { ArticleDetail } from '~/types/api'
import { buildCareDisplayRows } from '~/utils/articleCare'

const route = useRoute()
const api = useApiFetch()

const slugA = computed(() => {
  const raw = route.query.a
  return typeof raw === 'string' && raw.trim() ? raw.trim() : ''
})
const slugB = computed(() => {
  const raw = route.query.b
  return typeof raw === 'string' && raw.trim() ? raw.trim() : ''
})

const slugs = computed(() => [slugA.value, slugB.value].filter(Boolean))

const { data, pending } = await useAsyncData(
  () => `compare:${slugs.value.join('|')}`,
  async () => {
    const results = await Promise.all(
      slugs.value.map(async (slug) => {
        try {
          const article = await api<ArticleDetail>(`/api/v1/articles/${encodeURIComponent(slug)}`)
          return { slug, article, error: null as string | null }
        }
        catch {
          return { slug, article: null, error: `「${slug}」无法加载（可能未发布或不存在）` }
        }
      }),
    )
    return results
  },
  { watch: [slugs] },
)

const loadErrors = computed(() =>
  (data.value ?? []).filter((row) => row.error).map((row) => row.error!),
)

const articles = computed(() =>
  (data.value ?? [])
    .filter((row) => row.article)
    .map((row) => {
      const article = row.article!
      const careRows = buildCareDisplayRows(article.care).filter((r) =>
        ['光照与遮阳', '浇水与空气湿度', '基质、施肥与换盆', '越冬、越夏与通风'].includes(r.label),
      )
      const images = (article.atlas_images ?? []).filter((img) => img.public_url?.trim())
      return {
        slug: article.slug,
        title: article.title_zh,
        scientific: article.scientific_name,
        summary: article.summary_zh,
        cover: article.cover_url,
        tags: article.tags,
        tagLabels: (article.tags ?? []).map((t) => t.name_zh),
        care: article.care,
        careRows,
        bloomSeasons: article.phenology?.bloom_season_tags ?? [],
        plantHabit: article.morphology?.plant_habit ?? null,
        atlasThumbs: images.slice(0, 6),
      }
    }),
)

useSiteSeo({
  title: '对比',
  description: '并排对比两种花卉的养护、花期与图鉴信息。',
})
</script>
