<template>
  <div class="space-y-12 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute left-10 top-14 h-40 w-40 rounded-full bg-primary-muted/45 blur-3xl"
        aria-hidden="true"
      />
      <div class="relative max-w-prose">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          全文搜索 · FR-SEARCH-01
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          {{ headingTitle }}
        </h1>
        <p class="mt-4 text-base leading-relaxed text-ink-muted">
          结果来自 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">GET /api/v1/search</code>，
          支持关键词、分页与 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">sort</code>（相关度 / 更新时间）。
        </p>
        <p class="mt-3 text-sm text-ink-muted">
          在页面<strong class="font-medium text-ink">顶部搜索框</strong>提交后会回到本页并携带
          <code class="rounded bg-edge/35 px-1 text-xs">?q=</code>。
        </p>
      </div>
    </header>

    <section v-if="!q && !hasStructuredFilters" aria-labelledby="search-hint-heading" class="space-y-8">
      <h2 id="search-hint-heading" class="text-lg font-semibold text-ink">
        输入关键词后开始检索
      </h2>
      <ul
        v-if="searchData?.suggestions?.length"
        class="max-w-prose list-disc space-y-2 pl-5 text-sm leading-relaxed text-ink-muted"
      >
        <li v-for="(tip, index) in searchData.suggestions" :key="index">
          {{ tip }}
        </li>
      </ul>
      <div class="flex flex-wrap gap-3">
        <NuxtLink
          class="inline-flex min-h-11 items-center rounded-xl bg-primary px-6 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
          to="/browse"
        >
          百科浏览
        </NuxtLink>
        <NuxtLink
          class="inline-flex min-h-11 items-center rounded-xl border border-edge bg-surface-base px-6 text-sm font-medium text-ink hover:border-primary hover:text-primary"
          to="/atlas"
        >
          打开图鉴
        </NuxtLink>
      </div>
    </section>

    <section v-else class="space-y-6">
      <div
        v-if="searchPending"
        class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      >
        正在搜索…
      </div>

      <div
        v-else-if="searchError"
        class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
      >
        搜索请求失败，请确认后端已启动且已执行迁移 014。
      </div>

      <template v-else-if="searchData">
        <div class="rounded-xl border border-edge bg-surface-elevated/95 px-4 py-4 text-sm leading-relaxed text-ink-muted shadow-sm ring-1 ring-edge/60">
          共 <strong class="font-medium text-ink">{{ searchData.total }}</strong> 条命中；
          当前第 <strong class="font-medium text-ink">{{ searchData.page }}</strong> /
          {{ searchData.total_pages || 1 }} 页
        </div>

        <ul
          v-if="searchData.suggestions.length && searchData.items.length === 0"
          class="max-w-prose list-disc space-y-2 pl-5 text-sm text-ink-muted"
        >
          <li v-for="(tip, index) in searchData.suggestions" :key="`s-${index}`">
            {{ tip }}
          </li>
        </ul>

        <div v-if="resultRows.length" class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          <div
            v-for="row in resultRows"
            :key="row.slug"
            class="space-y-2"
          >
            <CatalogPlantCard
              :record="row.catalog"
              variant="browse"
            />
            <p
              v-if="row.snippetHtml"
              class="mt-2 line-clamp-3 text-sm leading-relaxed text-ink-muted"
              v-html="row.snippetHtml"
            />
          </div>
        </div>

        <div
          v-else
          class="rounded-2xl border border-dashed border-accent-warm/50 bg-accent-warm/10 px-6 py-14 text-center"
        >
          <p class="text-lg font-semibold text-ink">
            未找到匹配条目
          </p>
          <div class="mt-8 flex flex-wrap justify-center gap-3">
            <NuxtLink
              class="inline-flex min-h-11 items-center rounded-xl bg-primary px-6 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
              to="/browse"
            >
              百科浏览
            </NuxtLink>
            <NuxtLink
              class="inline-flex min-h-11 items-center rounded-xl border border-edge bg-surface-base px-6 text-sm font-medium text-ink hover:border-primary hover:text-primary"
              to="/atlas"
            >
              打开图鉴
            </NuxtLink>
          </div>
        </div>

        <nav
          v-if="searchData.total_pages > 1"
          class="flex flex-wrap items-center justify-center gap-3 pt-2"
          aria-label="分页"
        >
          <NuxtLink
            v-if="searchData.page > 1"
            :to="buildSearchLocation({ page: searchData.page - 1 })"
            replace
            class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink hover:border-primary hover:text-primary"
          >
            上一页
          </NuxtLink>
          <span class="text-sm text-ink-muted">
            第 {{ searchData.page }} / {{ searchData.total_pages }} 页
          </span>
          <NuxtLink
            v-if="searchData.page < searchData.total_pages"
            :to="buildSearchLocation({ page: searchData.page + 1 })"
            replace
            class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink hover:border-primary hover:text-primary"
          >
            下一页
          </NuxtLink>
        </nav>
      </template>
    </section>
  </div>
</template>

<script setup lang="ts">
import { articleSummaryToCatalogRecord } from '~/utils/articleCatalog'
import { highlightQueryInText } from '~/utils/searchHighlight'

const { q, listQuery, buildSearchLocation, hasStructuredFilters } = useSearchQuery()

const { data: searchData, pending: searchPending, error: searchError } = await useSearchResults(listQuery)

const headingTitle = computed(() => {
  if (q.value)
    return `「${q.value}」的搜索结果`
  if (hasStructuredFilters.value)
    return '筛选结果'
  return '全站检索'
})

const resultRows = computed(() =>
  (searchData.value?.items ?? []).map((item) => {
    const catalog = articleSummaryToCatalogRecord(item)
    const snippet = item.match_snippet?.trim()
    return {
      slug: item.slug,
      catalog: {
        ...catalog,
        introversion: snippet || catalog.introversion,
      },
      snippetHtml: snippet ? highlightQueryInText(snippet, q.value) : null,
    }
  }),
)

useSiteSeo({
  title: computed(() => (q.value ? `搜索 · ${q.value}` : '全站检索')),
  description: '花卉全文检索，数据来自 OpenAPI search 接口。',
})
</script>
