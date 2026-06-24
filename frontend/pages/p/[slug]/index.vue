<template>
  <article v-if="hasPageContent" class="catalog-page entry-page mx-auto w-full max-w-6xl space-y-6">
    <header class="overflow-hidden rounded-2xl border border-edge bg-surface-elevated shadow-sm ring-1 ring-edge/80">
      <div class="relative aspect-[21/9] min-h-[160px] max-h-[min(40vh,280px)] w-full sm:aspect-[2.4/1]">
        <div
          class="absolute inset-0"
          :style="{ backgroundImage: coverFallback }"
          aria-hidden="true"
        />
        <img
          v-if="coverPhoto && !heroBroken"
          :src="coverPhoto"
          alt=""
          width="1200"
          height="500"
          decoding="async"
          fetchpriority="high"
          class="absolute inset-0 h-full w-full object-cover object-center"
          @error="heroBroken = true"
        >
        <div
          class="absolute inset-0 bg-gradient-to-t from-black/55 via-black/10 to-transparent"
          aria-hidden="true"
        />
        <div class="absolute inset-x-0 bottom-0 p-6 sm:p-8">
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-white/85">
            条目
          </p>
          <div class="mt-3">
            <h1 class="text-balance text-2xl font-semibold tracking-tight text-white drop-shadow sm:text-3xl">
              {{ displayTitle }}
            </h1>
            <p class="mt-2 max-w-[60ch] text-sm text-white/85">
              学名：
              <span class="rounded bg-white/15 px-2 py-0.5 font-normal italic text-white/95">{{ scientificLine }}</span>
            </p>
            <p class="mt-1 max-w-[60ch] text-sm text-white/85">
              分类：
              <span class="rounded bg-white/15 px-2 py-0.5 font-normal text-white/95">{{ taxonomyLine }}</span>
            </p>
          </div>
        </div>
      </div>

      <div v-if="showHeaderSummary || apiAliases.length || apiTags.length || apiArticle" class="space-y-4 border-t border-edge px-5 py-5 sm:px-8">
        <p v-if="showHeaderSummary" class="text-sm leading-relaxed text-ink-muted lg:max-w-none">
          {{ apiSummary }}
        </p>
        <p v-if="apiAliases.length" class="text-sm text-ink-muted">
          别名：<span class="text-ink">{{ apiAliases.join('、') }}</span>
        </p>
        <div v-if="apiTags.length" class="flex flex-wrap items-center gap-2">
          <span class="text-xs font-semibold uppercase tracking-[0.14em] text-ink-muted">标签</span>
          <NuxtLink
            v-for="tag in apiTags"
            :key="tag.slug"
            :to="`/browse?topic=${encodeURIComponent(tag.slug)}`"
            class="inline-flex min-h-[36px] items-center rounded-full bg-primary-muted/45 px-3 py-1 text-xs font-medium text-ink transition hover:bg-primary-muted/70 hover:text-primary"
          >
            {{ tag.name_zh }}
          </NuxtLink>
        </div>
        <div v-if="apiArticle" class="flex flex-wrap items-center gap-3">
          <CatalogSuitabilityBadge :tags="apiTags" :care="apiArticle.care" />
        </div>
        <ArticleEntryActionBar
          v-if="apiArticle"
          :slug="slug"
          :article-id="apiArticle.id"
          :compare-record="detailCardRecord"
          @note="notePanelOpen = true"
          @report="reportModalOpen = true"
        />
      </div>
    </header>

    <nav class="-mx-px flex flex-wrap gap-2 border-b border-edge pb-2 text-sm md:gap-3" role="tablist" aria-label="条目章节">
      <button
        v-for="tab in tabs"
        :key="tab.value"
        type="button"
        role="tab"
        :aria-selected="activeTab === tab.value ? 'true' : 'false'"
        :aria-controls="`entry-panel-${tab.value}`"
        :id="`entry-tab-${tab.value}`"
        tabindex="0"
        class="rounded-t-lg px-3 py-2 font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :class="
          activeTab === tab.value
            ? 'border-b-2 border-primary text-primary'
            : 'border-b-2 border-transparent text-ink-muted hover:text-primary'
        "
        @click="selectEntryTab(tab.value)"
      >
        {{ tab.label }}
      </button>
    </nav>

    <section
      id="entry-panel-wiki"
      v-show="activeTab === 'wiki'"
      class="entry-tab-panel"
      role="tabpanel"
      aria-labelledby="entry-tab-wiki"
    >
      <div v-if="apiArticle" class="entry-tab-inner">
        <ArticleEntryFactsStrip :article="apiArticle" />
        <div v-if="apiBodyZh" class="min-w-0">
          <ArticleMarkdown :markdown="apiBodyZh" />
        </div>
        <CatalogEmptyState
          v-else
          title="暂无百科正文"
          description="该条目尚未录入详细说明，可先查看图鉴影像或来源链接。"
        />
      </div>

      <div v-else-if="mockEntry && !apiArticle" class="entry-tab-inner space-y-8">
        <div class="rounded-xl border-l-[3px] border-primary bg-primary-muted/10 px-5 py-4">
          <h2 class="text-xl font-semibold text-ink">
            花语
          </h2>
          <p class="mt-2 text-base font-medium leading-relaxed text-ink">
            {{ mockEntry.floriography }}
          </p>
        </div>
        <div class="space-y-4">
          <h2 class="text-xl font-semibold text-ink">
            文化意象与导读
          </h2>
          <p class="text-base leading-relaxed text-ink-muted">
            {{ mockEntry.introversion }}
          </p>
        </div>
        <div class="grid gap-6 sm:grid-cols-2">
          <div>
            <h3 class="text-sm font-semibold text-ink-muted">核心习性</h3>
            <p class="mt-2 text-base font-medium leading-relaxed text-ink">
              {{ mockEntry.coreHabit }}
            </p>
          </div>
          <div>
            <h3 class="text-sm font-semibold text-ink-muted">推荐地区</h3>
            <p class="mt-2 text-base leading-relaxed text-ink-muted">
              {{ mockEntry.regionTip }}
            </p>
          </div>
        </div>
      </div>
    </section>

    <section
      id="entry-panel-care"
      v-show="activeTab === 'care'"
      class="entry-tab-panel"
      role="tabpanel"
      aria-labelledby="entry-tab-care"
    >
      <div v-if="apiArticle" class="entry-tab-inner">
        <header>
          <h2 class="text-xl font-semibold text-ink">
            养护
          </h2>
          <p class="mt-2 text-sm text-ink-muted">
            以下信息来自开放数据源整理，仅供参考，不构成专业植保建议。
          </p>
        </header>

        <div v-if="careRowsFilled.length" class="grid gap-4 sm:grid-cols-2">
          <article
            v-for="row in careRowsFilled"
            :key="row.label"
            class="entry-care-card"
          >
            <h3 class="text-xs font-semibold uppercase tracking-[0.14em] text-primary-muted">
              {{ row.label }}
            </h3>
            <p class="mt-3 text-base leading-relaxed text-ink">
              {{ row.text }}
            </p>
          </article>
        </div>

        <CatalogEmptyState
          v-else
          title="暂无详细养护资料"
          description="开放数据源中养护字段较少；可先参考百科正文与图鉴影像。"
        />

        <p
          v-if="careRowsMissing.length && careRowsFilled.length"
          class="text-sm text-ink-muted"
        >
          另有 {{ careRowsMissing.length }} 项（如分布区域、繁殖方式等）待后续补充。
        </p>
      </div>

      <div v-else class="entry-tab-inner space-y-6">
        <h2 class="text-xl font-semibold text-ink">
          养护
        </h2>
        <dl class="space-y-6">
          <div v-for="row in careRows" :key="row.label">
            <dt class="text-xs font-semibold uppercase tracking-[0.14em] text-primary-muted">
              {{ row.label }}
            </dt>
            <dd
              class="mt-2 text-base leading-relaxed"
              :class="row.filled ? 'text-ink' : 'italic text-ink-muted'"
            >
              {{ row.text }}
            </dd>
          </div>
        </dl>
      </div>
    </section>

    <section
      id="entry-panel-atlas"
      v-show="activeTab === 'atlas'"
      class="entry-tab-panel"
      role="tabpanel"
      aria-labelledby="entry-tab-atlas"
    >
      <div class="entry-tab-inner space-y-6">
        <div>
          <h2 class="text-xl font-semibold text-ink">图谱与影像</h2>
          <p
            v-if="apiArticle && !atlasImagesFromApi.length"
            class="mt-2 text-sm text-ink-muted"
          >
            暂无图鉴影像。
          </p>
        </div>
        <ArticleImageGallery
          v-if="atlasImagesFromApi.length"
          :images="atlasImagesFromApi"
          :title="displayTitle"
        />
        <figure v-else-if="mockEntry && !apiArticle" class="overflow-hidden rounded-xl bg-surface-base ring-1 ring-edge">
        <div class="relative aspect-[4/3] w-full">
          <img
            v-if="!galleryBroken"
            :src="mockEntry.coverPhoto"
            :alt="displayTitle"
            width="960"
            height="720"
            loading="lazy"
            decoding="async"
            class="h-full w-full object-cover object-center"
            @error="galleryBroken = true"
          >
          <div
            v-else
            class="flex h-full w-full items-center justify-center bg-gradient-to-br from-surface-elevated to-surface-base p-6 text-center text-sm text-ink-muted"
          >
            配图暂时无法显示。
          </div>
        </div>
        </figure>
      </div>
    </section>

    <section
      id="entry-panel-sources"
      v-show="activeTab === 'sources'"
      class="entry-tab-panel"
      role="tabpanel"
      aria-labelledby="entry-tab-sources"
    >
      <div class="entry-tab-inner">
        <h2 class="text-xl font-semibold text-ink">
          来源与引用
        </h2>
        <ArticleSourcesList
          v-if="sourcesFromApi"
          class="mt-8"
          :sources="apiSources"
        />
        <p v-else class="mt-4 text-base leading-relaxed text-ink-muted">
          暂无来源信息。
        </p>
      </div>
    </section>

    <p
      v-if="showDisclaimer"
      class="rounded-xl border border-dashed border-edge bg-surface-base/80 px-5 py-4 text-xs leading-relaxed text-ink-muted"
    >
      {{ ARTICLE_DISCLAIMER_ZH }}
    </p>

    <ArticleNotePanel
      v-if="apiArticle?.id"
      v-model:open="notePanelOpen"
      :article-id="apiArticle.id"
      :article-title="displayTitle"
    />

    <ArticleReportModal
      v-if="apiArticle?.id"
      v-model:open="reportModalOpen"
      :article-id="apiArticle.id"
      :article-title="displayTitle"
    />
  </article>

  <div v-else-if="!articlePending" class="mx-auto max-w-2xl space-y-8 pb-12">
    <header class="rounded-2xl border border-dashed border-edge bg-surface-elevated/60 p-8 text-center">
      <h1 class="text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
        未找到该条目
      </h1>
      <p class="mx-auto mt-4 max-w-[48ch] text-sm leading-relaxed text-ink-muted">
        未找到该条目，可能尚未发布或链接有误。
      </p>
      <div class="mt-8 flex flex-wrap justify-center gap-3">
        <NuxtLink
          to="/"
          class="inline-flex min-h-10 items-center rounded-xl bg-primary px-5 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
        >
          回首页
        </NuxtLink>
        <NuxtLink
          to="/browse"
          class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-5 py-2 text-sm font-medium text-ink hover:border-primary hover:text-primary"
        >
          百科浏览
        </NuxtLink>
      </div>
    </header>
  </div>

  <div v-else class="mx-auto max-w-2xl py-16 text-center text-sm text-ink-muted">
    正在加载条目…
  </div>
</template>

<script setup lang="ts">
import {
  FIELD_MISSING_HINT,
  getFeaturedEntryBySlug,
} from '~/constants/entry-mock'
import { ARTICLE_DISCLAIMER_ZH } from '~/constants/article-legal'
import { buildCareDisplayRows, splitCareDisplayRows } from '~/utils/articleCare'
import { isSummaryRedundantWithBody } from '~/utils/articleSummary'
import { sourcesHasContent } from '~/constants/article-sources'

const ENTRY_TABS = [
  { label: '百科', value: 'wiki' },
  { label: '养护', value: 'care' },
  { label: '图鉴', value: 'atlas' },
  { label: '来源', value: 'sources' },
] as const

type EntryDetailTab = (typeof ENTRY_TABS)[number]['value']

const route = useRoute()
const router = useRouter()

const slug = computed(() => {
  const raw = route.params.slug
  return typeof raw === 'string' && raw.trim().length ? raw.trim() : 'unknown'
})

const DEFAULT_COVER_FALLBACK = 'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

const { data: apiArticle, pending: articlePending } = await useArticleDetail(slug)

const reportModalOpen = ref(false)
const notePanelOpen = ref(false)

const mockEntry = computed(() => getFeaturedEntryBySlug(slug.value))

const hasPageContent = computed(() => !!apiArticle.value || !!mockEntry.value)

const displayTitle = computed(() =>
  apiArticle.value?.title_zh ?? mockEntry.value?.commonName ?? slug.value,
)

const apiBodyZh = computed(() => apiArticle.value?.body_zh?.trim() || '')

function resolveApiCoverUrl(article: NonNullable<typeof apiArticle.value>): string | undefined {
  const direct = article.cover_url?.trim()
  if (direct)
    return direct
  const images = article.atlas_images ?? []
  const coverImg = images.find((img) => img.is_cover && img.public_url?.trim())
  if (coverImg?.public_url)
    return coverImg.public_url.trim()
  const first = images.find((img) => img.public_url?.trim())
  return first?.public_url?.trim()
}

const coverPhoto = computed(() => {
  if (apiArticle.value)
    return resolveApiCoverUrl(apiArticle.value)
  return mockEntry.value?.coverPhoto
})

const ogImageUrl = computed(() => coverPhoto.value?.trim() || undefined)

const coverFallback = computed(() => {
  if (apiArticle.value)
    return DEFAULT_COVER_FALLBACK
  return mockEntry.value?.coverFallback ?? DEFAULT_COVER_FALLBACK
})

const tabs = ENTRY_TABS

const heroBroken = ref(false)
const galleryBroken = ref(false)

watch([mockEntry, apiArticle], () => {
  heroBroken.value = false
  galleryBroken.value = false
})

const scientificLine = computed(() =>
  apiArticle.value?.scientific_name?.trim() || FIELD_MISSING_HINT,
)

const taxonomyLine = computed(() => {
  const article = apiArticle.value
  if (!article)
    return FIELD_MISSING_HINT
  const parts = [article.class_zh, article.order_zh, article.family_zh, article.genus_zh]
    .map(value => value?.trim())
    .filter((value): value is string => Boolean(value))
  return parts.length ? parts.join(' · ') : FIELD_MISSING_HINT
})

const apiSummary = computed(() => apiArticle.value?.summary_zh?.trim() || '')

const showHeaderSummary = computed(() => {
  const summary = apiSummary.value
  if (!summary)
    return false
  if (!apiBodyZh.value)
    return true
  return !isSummaryRedundantWithBody(summary, apiBodyZh.value)
})

const apiAliases = computed(() => apiArticle.value?.aliases ?? [])

const apiTags = computed(() => apiArticle.value?.tags ?? [])

const detailCardRecord = computed(() => {
  const article = apiArticle.value
  if (!article)
    return null
  return {
    slug: article.slug,
    title_zh: article.title_zh,
    summary_zh: article.summary_zh?.trim() || '',
    scientific_name: article.scientific_name,
    cover_url: coverPhoto.value ?? null,
    coverFallback: DEFAULT_COVER_FALLBACK,
    tags: article.tags ?? [],
    bloomSeasonTags: article.phenology?.bloom_season_tags ?? [],
    plantHabit: article.morphology?.plant_habit ?? null,
    flowerColors: article.morphology?.flower_colors ?? [],
  }
})

const atlasImagesFromApi = computed(() => apiArticle.value?.atlas_images ?? [])

const TAB_QUERY_ALIASES = {
  article: 'wiki',
  gallery: 'atlas',
} as Record<string, EntryDetailTab>

function normalizeTabQuery(raw: string | undefined): EntryDetailTab {
  if (!raw?.length)
    return 'wiki'
  const aliased = TAB_QUERY_ALIASES[raw] ?? raw
  const known = tabs.find((t) => t.value === aliased)
  return known ? known.value : 'wiki'
}

function queryTabStr(tab: unknown) {
  if (typeof tab === 'string')
    return tab.trim() || undefined
  if (Array.isArray(tab) && typeof tab[0] === 'string')
    return tab[0].trim() || undefined
  return undefined
}

const resolvedTab = computed((): EntryDetailTab => normalizeTabQuery(queryTabStr(route.query.tab)))

/** 本地 Tab 状态：先切换面板，再同步 URL，避免路由过渡干扰 */
const activeTab = ref<EntryDetailTab>(resolvedTab.value)

watch(resolvedTab, (tab) => {
  activeTab.value = tab
}, { immediate: true })

function selectEntryTab(tab: EntryDetailTab) {
  if (activeTab.value === tab)
    return
  activeTab.value = tab
  router.replace({ path: `/p/${slug.value}`, query: tabQueryFor(tab) })
}

watch(
  () => ({
    rawTab: route.query.tab,
    slug: slug.value,
    hasEntry: hasPageContent.value,
  }),
  async ({ rawTab, slug: s, hasEntry }) => {
    if (!hasEntry || !import.meta.client)
      return
    const tab = queryTabStr(rawTab)
    if (tab === 'article') {
      await navigateTo(`/p/${s}`, { replace: true })
    }
    else if (tab === 'gallery') {
      await navigateTo({ path: `/p/${s}`, query: { tab: 'atlas' } }, { replace: true })
    }
  },
  { flush: 'post' },
)

function tabQueryFor(value: EntryDetailTab): Record<string, string> | Record<string, never> {
  return value === 'wiki' ? {} : { tab: value }
}

const apiSources = computed(() => apiArticle.value?.sources ?? [])

const sourcesFromApi = computed(() => sourcesHasContent(apiSources.value))

const showDisclaimer = computed(() => apiArticle.value?.disclaimer_anchor === true)

const careRows = computed(() =>
  buildCareDisplayRows(
    apiArticle.value?.care,
    apiArticle.value ? undefined : mockEntry.value,
    { plantHabit: apiArticle.value?.morphology?.plant_habit ?? null },
  ),
)

const careRowsSplit = computed(() => splitCareDisplayRows(careRows.value))
const careRowsFilled = computed(() => careRowsSplit.value.filled)
const careRowsMissing = computed(() => careRowsSplit.value.missing)

function excerptFromBody(body: string, maxLen = 120) {
  const plain = body.replace(/[#*`>\[\]]/g, '').replace(/\s+/g, ' ').trim()
  if (plain.length <= maxLen)
    return plain
  return `${plain.slice(0, maxLen)}…`
}

const pageTitle = computed(() => displayTitle.value)

useSiteSeo({
  title: pageTitle,
  description: computed(() => {
    if (apiBodyZh.value)
      return excerptFromBody(apiBodyZh.value)
    if (mockEntry.value)
      return mockEntry.value.introversion?.slice(0, 120) || `${mockEntry.value.commonName} — 花卉百科条目`
    return '未找到该花卉条目。'
  }),
  canonicalPath: computed(() => `/p/${slug.value}`),
  ogType: 'article',
  ogImage: ogImageUrl,
})

useArticleJsonLd({
  article: apiArticle,
  slug,
})
</script>
