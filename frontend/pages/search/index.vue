<template>
  <div class="catalog-page">
    <CatalogPageHeading :title="headingTitle" />

    <section
      v-if="!q && !hasStructuredFilters"
      class="py-20 text-center"
      aria-label="搜索引导"
    >
      <p class="text-sm text-ink-muted">
        使用顶部搜索框检索花卉条目
      </p>
      <div class="mt-6 flex flex-wrap justify-center gap-2">
        <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/browse">
          百科浏览
        </NuxtLink>
        <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/atlas">
          图鉴
        </NuxtLink>
      </div>
    </section>

    <template v-else>
      <div
        v-if="searchPending"
        class="py-16 text-center text-sm text-ink-muted"
        role="status"
      >
        搜索中…
      </div>

      <CatalogEmptyState
        v-else-if="searchError"
        title="搜索失败"
        description="请稍后重试"
      />

      <template v-else-if="searchData">
        <CatalogResultsBar
          :total="searchData.total"
          :page="searchData.page"
          :total-pages="searchData.total_pages || 1"
        />

        <div v-if="resultRows.length" class="grid gap-3">
          <div
            v-for="row in resultRows"
            :key="row.slug"
            class="space-y-1.5"
          >
            <PlantCard :record="row.catalog" variant="landscape" show-compare />
            <p
              v-if="row.snippetHtml"
              class="line-clamp-2 px-1 text-sm leading-relaxed text-ink-muted"
              v-html="row.snippetHtml"
            />
          </div>
        </div>

        <CatalogEmptyState
          v-else
          title="未找到匹配条目"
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

        <CatalogPagination
          :page="searchData.page"
          :total-pages="searchData.total_pages"
          :prev-to="buildSearchLocation({ page: searchData.page - 1 })"
          :next-to="buildSearchLocation({ page: searchData.page + 1 })"
        />
      </template>
    </template>
  </div>
</template>

<script setup lang="ts">
import { articleSummaryToCatalogRecord } from '~/utils/articleCatalog'
import { highlightQueryInText } from '~/utils/searchHighlight'

const { q, listQuery, buildSearchLocation, hasStructuredFilters } = useSearchQuery()

const { data: searchData, pending: searchPending, error: searchError } = await useSearchResults(listQuery)

const headingTitle = computed(() => {
  if (q.value)
    return `「${q.value}」`
  if (hasStructuredFilters.value)
    return '筛选结果'
  return '搜索'
})

const resultRows = computed(() =>
  (searchData.value?.items ?? []).map((item) => {
    const catalog = articleSummaryToCatalogRecord(item)
    const snippet = item.match_snippet?.trim()
    return {
      slug: item.slug,
      catalog: {
        ...catalog,
        summary_zh: snippet || catalog.summary_zh,
      },
      snippetHtml: snippet ? highlightQueryInText(snippet, q.value) : null,
    }
  }),
)

useSiteSeo({
  title: computed(() => (q.value ? `搜索 · ${q.value}` : '全站检索')),
  description: '在全站百科与图鉴中检索花卉条目。',
})
</script>
