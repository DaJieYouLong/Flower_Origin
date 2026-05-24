<template>
  <article v-if="entry" class="space-y-10 pb-12">
    <!-- 顶区：配图 + 标题（UI 文档 §6.2：条目 H1 以 text-2xl～text-3xl 为刻度） -->
    <header class="overflow-hidden rounded-2xl border border-edge bg-surface-elevated shadow-sm ring-1 ring-edge/80">
      <div class="relative aspect-[21/9] min-h-[160px] max-h-[min(40vh,280px)] w-full sm:aspect-[2.4/1]">
        <div
          class="absolute inset-0"
          :style="{ backgroundImage: entry.coverFallback }"
          aria-hidden="true"
        />
        <img
          v-if="!heroBroken"
          :src="entry.coverPhoto"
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
          <p class="text-xs font-semibold uppercase tracking-[0.2em] text-white/85">条目 · 占位数据</p>
          <div class="mt-3">
            <h1 class="text-balance text-2xl font-semibold tracking-tight text-white drop-shadow sm:text-3xl">
              {{ entry.commonName }}
            </h1>
            <p class="mt-2 max-w-[60ch] text-sm text-white/85">
              学名与规范分类名：
              <span class="rounded bg-white/15 px-2 py-0.5 font-normal text-white/95">{{ latinLine }}</span>
            </p>
          </div>
        </div>
      </div>

      <div class="border-t border-edge px-5 py-5 sm:px-8">
        <p class="text-sm text-ink-muted">
          路由标识
          <code class="ml-1 rounded bg-primary-muted/25 px-2 py-px text-xs text-ink">{{ slug }}</code>
          · 与首页「阅读条目」策展一致；后端就绪后由 API 字段接管。
        </p>
      </div>
    </header>

    <!-- 同页操作条：前端路由 §1.3⑤、§2.5 + UI §4.2（次要按钮权重低于 Tab） -->
    <div
      class="-mt-4 flex flex-wrap items-center gap-2 sm:gap-3"
      role="toolbar"
      aria-label="条目操作"
    >
      <NuxtLink
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="loginRedirectHref"
      >
        收藏
      </NuxtLink>
      <NuxtLink
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="loginRedirectHref"
      >
        笔记
      </NuxtLink>
      <NuxtLink
        class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-elevated hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :to="loginRedirectHref"
      >
        投稿
      </NuxtLink>
      <button
        type="button"
        disabled
        class="inline-flex min-h-[44px] cursor-not-allowed items-center rounded-lg px-4 py-2 text-sm font-medium text-ink-muted ring-1 ring-edge/70 opacity-70"
        title="举报表单占位，后续对齐 FR-UGC-04"
      >
        举报
      </button>
      <span class="w-full shrink-0 text-xs text-ink-muted sm:w-auto">
        未登录时收藏 / 笔记 / 投稿将进入登录页并携带回跳路径（占位行为）。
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
      <p class="rounded-lg border border-dashed border-edge bg-surface-base/80 px-4 py-3 text-sm leading-relaxed text-ink-muted">
        {{ MOCK_ARTICLE_NOTICE }}
      </p>

      <div class="rounded-xl border-l-[3px] border-primary bg-primary-muted/10 px-5 py-4">
        <h2 class="text-xl font-semibold text-ink">
          花语
        </h2>
        <p class="mt-2 text-base font-medium leading-relaxed text-ink">
          {{ entry.floriography }}
        </p>
      </div>

      <div class="space-y-4">
        <h2 class="text-xl font-semibold text-ink">
          文化意象与导读
        </h2>
        <p class="text-base leading-relaxed text-ink-muted">
          {{ entry.introversion }}
        </p>
      </div>

      <div class="grid gap-6 sm:grid-cols-2">
        <div>
          <h3 class="text-sm font-semibold text-ink-muted">核心习性</h3>
          <p class="mt-2 text-base font-medium leading-relaxed text-ink">
            {{ entry.coreHabit }}
          </p>
        </div>
        <div>
          <h3 class="text-sm font-semibold text-ink-muted">推荐地区</h3>
          <p class="mt-2 text-base leading-relaxed text-ink-muted">
            {{ entry.regionTip }}
          </p>
        </div>
      </div>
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
        下列「已填」项来自策展导读；其余字段待后台录入后与本页对接。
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
        <p class="mt-2 text-sm text-ink-muted">{{ MOCK_GALLERY_EXTRA_NOTICE }}</p>
      </div>
      <figure class="overflow-hidden rounded-xl bg-surface-base ring-1 ring-edge">
        <div class="relative aspect-[4/3] w-full max-w-2xl">
          <img
            v-if="!galleryBroken"
            :src="entry.coverPhoto"
            :alt="`${entry.commonName} 占位配图`"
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
    </section>

    <!-- 来源 -->
    <section
      id="entry-panel-sources"
      v-show="resolvedTab === 'sources'"
      class="rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      role="tabpanel"
      aria-labelledby="entry-tab-sources"
    >
      <h2 class="text-xl font-semibold text-ink">来源与引用</h2>
      <p class="mt-4 text-base leading-relaxed text-ink-muted">
        {{ MOCK_SOURCES_NOTICE }}
      </p>
      <p class="mt-4 text-sm italic text-ink-muted">
        {{ FIELD_MISSING_HINT }}：具体文献条目、数据库条目 ID 与访问日期。
      </p>
    </section>
  </article>

  <!-- 非策展 slug：无占位花材数据（友好提示，不写内部栈；对齐 FR-BROWSE-04 精神） -->
  <div v-else class="mx-auto max-w-2xl space-y-8 pb-12">
    <header class="rounded-2xl border border-dashed border-edge bg-surface-elevated/60 p-8 text-center">
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-primary">条目</p>
      <h1 class="mt-3 text-2xl font-semibold tracking-tight text-ink sm:text-3xl">
        暂无策展占位
      </h1>
      <p class="mx-auto mt-4 max-w-[48ch] text-sm leading-relaxed text-ink-muted">
        本站当前仅有首页展示的
        <strong class="font-medium text-ink">五种花卉</strong>
        策展数据可用于预览条目页。该地址对应的 slug 不在策展列表中，故无界面占位内容。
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
</template>

<script setup lang="ts">
import {
  FIELD_MISSING_HINT,
  MOCK_ARTICLE_NOTICE,
  MOCK_GALLERY_EXTRA_NOTICE,
  MOCK_SOURCES_NOTICE,
  getFeaturedEntryBySlug,
} from '~/constants/entry-mock'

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

const entry = computed(() => getFeaturedEntryBySlug(slug.value))

const tabs = ENTRY_TABS

const heroBroken = ref(false)
const galleryBroken = ref(false)

watch(entry, () => {
  heroBroken.value = false
  galleryBroken.value = false
})

const latinLine = computed(() => FIELD_MISSING_HINT)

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
    hasEntry: !!entry.value,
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

const careRows = computed(() => {
  const e = entry.value
  if (!e) return []
  return [
    { label: '核心习性', text: e.coreHabit, filled: true },
    { label: '分布与栽培区域', text: e.regionTip, filled: true },
    { label: '浇水与空气湿度', text: FIELD_MISSING_HINT, filled: false },
    { label: '光照与遮阳', text: FIELD_MISSING_HINT, filled: false },
    { label: '基质、施肥与换盆', text: FIELD_MISSING_HINT, filled: false },
    { label: '越冬、越夏与通风', text: FIELD_MISSING_HINT, filled: false },
    { label: '繁殖方式', text: FIELD_MISSING_HINT, filled: false },
    { label: '常见病虫害与安全提示', text: FIELD_MISSING_HINT, filled: false },
  ] as const
})

const pageTitle = computed(() =>
  entry.value ? entry.value.commonName : `条目「${slug.value}」暂无占位`,
)

useSiteSeo({
  title: pageTitle,
  description: computed(() =>
    entry.value
      ? `${entry.value.commonName}：花语与策展导读占位，正式百科正文与来源待 API 接入。`
      : `slug「${slug.value}」暂无首页策展占位数据。`,
  ),
  canonicalPath: computed(() => `/p/${slug.value}`),
  ogType: 'article',
})

/** ISR/SWR：`nuxt.config` routeRules 已配置 `/p/**` */
</script>
