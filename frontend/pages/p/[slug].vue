<template>
  <article v-if="hasPageContent" class="space-y-10 pb-12">
    <!-- 顶区：配图 + 标题（UI 文档 §6.2：条目 H1 以 text-2xl～text-3xl 为刻度） -->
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
            {{ headerEyebrow }}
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

      <div class="border-t border-edge px-5 py-5 sm:px-8">
        <p class="text-sm text-ink-muted">
          路由标识
          <code class="ml-1 rounded bg-primary-muted/25 px-2 py-px text-xs text-ink">{{ slug }}</code>
          <template v-if="apiArticle">
            · 正文来自 API（{{ apiArticle.updated_at.slice(0, 10) }} 更新）
          </template>
          <template v-else>
            · 与首页「阅读条目」策展一致；后端就绪后由 API 字段接管。
          </template>
        </p>
        <p v-if="apiSummary" class="mt-3 max-w-prose text-sm leading-relaxed text-ink-muted">
          {{ apiSummary }}
        </p>
        <p v-if="apiAliases.length" class="mt-3 text-sm text-ink-muted">
          别名：<span class="text-ink">{{ apiAliases.join('、') }}</span>
        </p>
        <div v-if="apiTags.length" class="mt-4 flex flex-wrap items-center gap-2">
          <span class="text-xs font-semibold uppercase tracking-[0.14em] text-ink-muted">标签</span>
          <NuxtLink
            v-for="tag in apiTags"
            :key="tag.slug"
            :to="`/browse?tag=${encodeURIComponent(tag.slug)}`"
            class="inline-flex min-h-[36px] items-center rounded-full bg-primary-muted/45 px-3 py-1 text-xs font-medium text-ink transition hover:bg-primary-muted/70 hover:text-primary"
          >
            {{ tag.name_zh }}
          </NuxtLink>
        </div>
      </div>
    </header>

    <!-- 同页操作条：前端路由 §1.3⑤、§2.5 + UI §4.2（次要按钮权重低于 Tab） -->
    <div
      class="-mt-4 flex flex-wrap items-center gap-2 sm:gap-3"
      role="toolbar"
      aria-label="条目操作"
    >
      <button
        v-if="canUsePersonalization"
        type="button"
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium ring-1 ring-edge transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 disabled:opacity-60"
        :class="
          isFavorited
            ? 'bg-primary-muted/35 text-primary ring-primary/40'
            : 'text-ink hover:bg-surface-elevated hover:text-primary'
        "
        :disabled="favoriteBusy"
        :aria-pressed="isFavorited ? 'true' : 'false'"
        @click="toggleFavorite"
      >
        {{ favoriteBusy ? '处理中…' : isFavorited ? '已收藏' : '收藏' }}
      </button>
      <NuxtLink
        v-else
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="loginRedirectHref"
      >
        收藏
      </NuxtLink>
      <NuxtLink
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="noteActionHref"
      >
        笔记
      </NuxtLink>
      <NuxtLink
        v-if="canContribute"
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="contributeHref"
      >
        投稿
      </NuxtLink>
      <NuxtLink
        v-else
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="loginRedirectHref"
      >
        投稿
      </NuxtLink>
      <button
        v-if="canReport"
        type="button"
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        @click="reportModalOpen = true"
      >
        举报
      </button>
      <button
        v-else
        type="button"
        disabled
        class="inline-flex min-h-[44px] cursor-not-allowed items-center rounded-lg px-4 py-2 text-sm font-medium text-ink-muted ring-1 ring-edge/70 opacity-70"
        title="仅对已发布的 API 条目可举报"
      >
        举报
      </button>
      <span class="w-full shrink-0 text-xs text-ink-muted sm:w-auto">
        <template v-if="canUsePersonalization">
          收藏与笔记已对接 API；仅对已发布条目生效。
        </template>
        <template v-else-if="user">
          当前为策展预览条目，收藏 / 笔记需等待 API 条目发布。
        </template>
        <template v-else>
          未登录时收藏 / 笔记 / 投稿将进入登录页并携带回跳路径。
        </template>
      </span>
    </div>

    <!-- 页内 Tab：前端路由 §1.3⑤、§2.5：`?tab=wiki|care|atlas|sources`，切换 replace 以防历史栈爆炸 -->
    <nav class="-mx-px flex flex-wrap gap-2 border-b border-edge pb-2 text-sm md:gap-3" role="tablist" aria-label="条目章节">
      <NuxtLink
        v-for="tab in tabs"
        :key="tab.value"
        :to="{ path: `/p/${slug}`, query: tabQueryFor(tab.value) }"
        replace
        role="tab"
        :aria-selected="resolvedTab === tab.value ? 'true' : 'false'"
        :aria-controls="`entry-panel-${tab.value}`"
        :id="`entry-tab-${tab.value}`"
        tabindex="0"
        class="rounded-t-lg px-3 py-2 font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        active-class=""
        exact-active-class=""
        :class="
          resolvedTab === tab.value
            ? 'border-b-2 border-primary text-primary'
            : 'border-b-2 border-transparent text-ink-muted hover:text-primary'
        "
      >
        {{ tab.label }}
      </NuxtLink>
    </nav>

    <!-- 百科（对应 SRS `body_zh` 占位） -->
    <section
      id="entry-panel-wiki"
      v-show="resolvedTab === 'wiki'"
      class="space-y-8 rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      role="tabpanel"
      aria-labelledby="entry-tab-wiki"
    >
      <p
        v-if="showMockWikiNotice"
        class="rounded-lg border border-dashed border-edge bg-surface-base/80 px-4 py-3 text-sm leading-relaxed text-ink-muted"
      >
        {{ MOCK_ARTICLE_NOTICE }}
      </p>

      <div
        v-if="apiBodyZh"
        class="max-w-prose rounded-xl border border-edge bg-surface-base/60 px-5 py-4"
      >
        <ArticleMarkdown :markdown="apiBodyZh" />
      </div>

      <template v-if="mockEntry && !apiBodyZh">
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
      </template>
    </section>

    <!-- 养护 -->
    <section
      id="entry-panel-care"
      v-show="resolvedTab === 'care'"
      class="rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      role="tabpanel"
      aria-labelledby="entry-tab-care"
    >
      <h2 class="text-xl font-semibold text-ink">
        结构化养护
      </h2>
      <p class="mt-2 text-sm text-ink-muted">
        <template v-if="careFromApi">
          下列结构化字段来自 API <code class="rounded bg-primary-muted/25 px-1 text-xs">care</code> JSON；
          未录入项仍显示「{{ FIELD_MISSING_HINT }}」。
        </template>
        <template v-else-if="mockEntry">
          下列「已填」项来自策展导读；其余字段待后台录入后与本页对接。
        </template>
        <template v-else>
          暂无养护数据。
        </template>
      </p>
      <dl class="mt-8 space-y-6">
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
    </section>

    <!-- 图鉴 -->
    <section
      id="entry-panel-atlas"
      v-show="resolvedTab === 'atlas'"
      class="space-y-6 rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      role="tabpanel"
      aria-labelledby="entry-tab-atlas"
    >
      <div>
        <h2 class="text-xl font-semibold text-ink">图谱与影像</h2>
        <p v-if="atlasImagesFromApi.length" class="mt-2 text-sm text-ink-muted">
          下列图鉴影像来自 API <code class="rounded bg-primary-muted/25 px-1 text-xs">atlas_images</code>；
          封面图同步用于页顶 Hero。
        </p>
        <p v-else class="mt-2 text-sm text-ink-muted">{{ MOCK_GALLERY_EXTRA_NOTICE }}</p>
      </div>
      <ArticleImageGallery
        v-if="atlasImagesFromApi.length"
        :images="atlasImagesFromApi"
        :title="displayTitle"
      />
      <figure v-else-if="mockEntry" class="overflow-hidden rounded-xl bg-surface-base ring-1 ring-edge">
        <div class="relative aspect-[4/3] w-full max-w-2xl">
          <img
            v-if="!galleryBroken"
            :src="mockEntry.coverPhoto"
            :alt="`${displayTitle} 占位配图`"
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
            配图加载失败，已回退为纸感底；可回到首页对应章节查看原图路径是否配置正确。
          </div>
        </div>
        <figcaption class="border-t border-edge px-4 py-3 text-xs text-ink-muted">
          当前展示为策展用单张占位图；相册、轮播与多比例缩略图暂未实现。
        </figcaption>
      </figure>
      <p v-else class="text-sm text-ink-muted">
        暂无策展配图；图鉴影像将在媒体模块接入后展示。
      </p>
    </section>

    <!-- 来源 -->
    <section
      id="entry-panel-sources"
      v-show="resolvedTab === 'sources'"
      class="rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      role="tabpanel"
      aria-labelledby="entry-tab-sources"
    >
      <h2 class="text-xl font-semibold text-ink">
        来源与引用
      </h2>
      <p v-if="sourcesFromApi" class="mt-2 text-sm text-ink-muted">
        下列可追溯来源来自 API <code class="rounded bg-primary-muted/25 px-1 text-xs">sources</code> JSON；
        外链将在新标签页打开。
      </p>
      <ArticleSourcesList
        v-if="sourcesFromApi"
        class="mt-8"
        :sources="apiSources"
      />
      <template v-else>
        <p class="mt-4 text-base leading-relaxed text-ink-muted">
          {{ MOCK_SOURCES_NOTICE }}
        </p>
        <p class="mt-4 text-sm italic text-ink-muted">
          {{ FIELD_MISSING_HINT }}：具体文献条目、数据库条目 ID 与访问日期。
        </p>
      </template>
    </section>

    <p
      v-if="showDisclaimer"
      class="rounded-xl border border-dashed border-edge bg-surface-base/80 px-5 py-4 text-xs leading-relaxed text-ink-muted"
    >
      {{ ARTICLE_DISCLAIMER_ZH }}
    </p>

    <ArticleReportModal
      v-if="apiArticle?.id"
      v-model:open="reportModalOpen"
      :article-id="apiArticle.id"
      :article-title="displayTitle"
    />
  </article>

  <!-- 无 API 条目且无策展 mock -->
  <div v-else-if="!articlePending" class="mx-auto max-w-2xl space-y-8 pb-12">
    <header class="rounded-2xl border border-dashed border-edge bg-surface-elevated/60 p-8 text-center">
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-primary">条目</p>
      <h1 class="mt-3 text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
        未找到该条目
      </h1>
      <p class="mx-auto mt-4 max-w-[48ch] text-sm leading-relaxed text-ink-muted">
        该 slug 暂无已发布条目，也不在首页策展预览列表中。请检查链接，或从百科浏览查找其他花卉。
      </p>
      <p class="mt-3 text-xs text-ink-muted">
        标识：
        <code class="rounded bg-primary-muted/25 px-2 py-px text-ink">{{ slug }}</code>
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
  MOCK_ARTICLE_NOTICE,
  MOCK_GALLERY_EXTRA_NOTICE,
  MOCK_SOURCES_NOTICE,
  getFeaturedEntryBySlug,
} from '~/constants/entry-mock'
import { ARTICLE_DISCLAIMER_ZH } from '~/constants/article-legal'
import { buildCareDisplayRows, careHasApiContent } from '~/utils/articleCare'
import { sourcesHasContent } from '~/constants/article-sources'

const ENTRY_TABS = [
  { label: '百科', value: 'wiki' },
  { label: '养护', value: 'care' },
  { label: '图鉴', value: 'atlas' },
  { label: '来源', value: 'sources' },
] as const

/** 前端路由 §2.5：`?tab=wiki | care | atlas | sources` */
type EntryDetailTab = (typeof ENTRY_TABS)[number]['value']

const route = useRoute()

const slug = computed(() => {
  const raw = route.params.slug
  return typeof raw === 'string' && raw.trim().length ? raw.trim() : 'unknown'
})

const DEFAULT_COVER_FALLBACK = 'linear-gradient(165deg, #f6fafc 0%, #eef5f6 42%, #e8f0ec 100%)'

const { data: apiArticle, pending: articlePending } = await useArticleDetail(slug)

const user = useAuthUser()
const articleIdRef = computed(() => apiArticle.value?.id)
const { isFavorited, favoriteBusy, toggleFavorite } = useArticleFavorite(articleIdRef)

const canUsePersonalization = computed(() => !!user.value && !!apiArticle.value?.id)

const canContribute = computed(() => !!user.value?.email_verified && !!apiArticle.value?.id)

const canReport = computed(() => !!apiArticle.value?.id)

const reportModalOpen = ref(false)

const mockEntry = computed(() => getFeaturedEntryBySlug(slug.value))

const hasPageContent = computed(() => !!apiArticle.value || !!mockEntry.value)

const displayTitle = computed(() =>
  apiArticle.value?.title_zh ?? mockEntry.value?.commonName ?? slug.value,
)

const apiBodyZh = computed(() => apiArticle.value?.body_zh?.trim() || '')

const showMockWikiNotice = computed(() => !!mockEntry.value && !apiBodyZh.value)

const headerEyebrow = computed(() =>
  apiArticle.value ? '条目' : '条目 · 占位数据',
)

const coverPhoto = computed(() =>
  apiArticle.value?.cover_url ?? mockEntry.value?.coverPhoto,
)

const ogImageUrl = computed(() => coverPhoto.value?.trim() || undefined)

const coverFallback = computed(() =>
  mockEntry.value?.coverFallback ?? DEFAULT_COVER_FALLBACK,
)

const tabs = ENTRY_TABS

const heroBroken = ref(false)
const galleryBroken = ref(false)

watch([mockEntry, apiArticle], () => {
  heroBroken.value = false
  galleryBroken.value = false
})

const taxonomyLine = computed(() => {
  const parts: string[] = []
  if (apiArticle.value?.family_zh)
    parts.push(apiArticle.value.family_zh)
  if (apiArticle.value?.genus_zh)
    parts.push(apiArticle.value.genus_zh)
  if (parts.length)
    return parts.join(' · ')
  return FIELD_MISSING_HINT
})

const scientificLine = computed(() =>
  apiArticle.value?.scientific_name?.trim() || FIELD_MISSING_HINT,
)

const apiSummary = computed(() => apiArticle.value?.summary_zh?.trim() || '')

const apiAliases = computed(() => apiArticle.value?.aliases ?? [])

const apiTags = computed(() => apiArticle.value?.tags ?? [])

const atlasImagesFromApi = computed(() => apiArticle.value?.atlas_images ?? [])

/** 旧占位实现曾使用 `article` / `gallery`，在此兼容并改写为文档约定值 */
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

/** 规范化地址栏 query，使深链关键词与 《前端路由》§2.5 一致 */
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

const loginRedirectHref = computed(() => {
  const path = encodeURIComponent(route.fullPath)
  return `/login?redirect=${path}`
})

const noteActionHref = computed(() => {
  if (canUsePersonalization.value && apiArticle.value?.id) {
    const q = new URLSearchParams({ slug: slug.value })
    return `/me/notes/${apiArticle.value.id}?${q.toString()}`
  }
  return loginRedirectHref.value
})

const contributeHref = computed(() => `/p/${slug.value}/contribute`)

const careFromApi = computed(() => careHasApiContent(apiArticle.value?.care))

const apiSources = computed(() => apiArticle.value?.sources ?? [])

const sourcesFromApi = computed(() => sourcesHasContent(apiSources.value))

const showDisclaimer = computed(() => apiArticle.value?.disclaimer_anchor === true)

const careRows = computed(() =>
  buildCareDisplayRows(apiArticle.value?.care, mockEntry.value),
)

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
      return `${mockEntry.value.commonName}：花语与策展导读占位，正式百科正文与来源待 API 接入。`
    return `slug「${slug.value}」暂无已发布条目。`
  }),
  canonicalPath: computed(() => `/p/${slug.value}`),
  ogType: 'article',
  ogImage: ogImageUrl,
})

useArticleJsonLd({
  article: apiArticle,
  slug,
})

/** ISR/SWR：`nuxt.config` routeRules 已配置 `/p/**` */
</script>
