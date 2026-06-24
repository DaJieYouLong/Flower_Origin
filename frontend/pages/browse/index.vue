<template>
  <div class="catalog-page">
    <CatalogPageHeading title="百科浏览" />

    <section class="catalog-filter-panel space-y-5" aria-label="筛选">
      <CatalogBrowseTaxonomyFilter
        :facet-data="facetData"
        :facets-pending="facetsPending"
      />
      <div class="border-t border-edge/80 pt-5">
        <CatalogBrowseTopicChips />
      </div>
    </section>

    <div
      v-if="showListLoading"
      class="py-16 text-center text-sm text-ink-muted"
      role="status"
    >
      加载中…
    </div>

    <CatalogEmptyState
      v-else-if="listError"
      title="列表加载失败"
      description="请稍后重试"
    />

    <template v-else-if="listData">
      <CatalogResultsBar
        :total="listData.total"
        :page="listData.page"
        :total-pages="listData.total_pages || 1"
        :context="activeFilterSummary"
      >
        <template v-if="hasActiveFilters" #actions>
          <NuxtLink
            class="ui-btn-ghost ui-btn-sm"
            :to="buildBrowseLocation({
              page: 1,
              taxon_class: undefined,
              taxon_order: undefined,
              family: undefined,
              genus: undefined,
              topic: undefined,
            })"
            replace
          >
            清除筛选
          </NuxtLink>
        </template>
      </CatalogResultsBar>

      <div v-if="catalogRows.length" class="grid gap-3">
        <PlantCard
          v-for="row in catalogRows"
          :key="row.slug"
          :record="row"
          variant="landscape"
          show-compare
        />
      </div>

      <CatalogEmptyState
        v-else
        title="无匹配条目"
      >
        <template #actions>
          <NuxtLink
            class="ui-btn-secondary ui-btn-sm"
            :to="buildBrowseLocation({
              page: 1,
              taxon_class: undefined,
              taxon_order: undefined,
              family: undefined,
              genus: undefined,
              topic: undefined,
            })"
            replace
          >
            查看全部
          </NuxtLink>
        </template>
      </CatalogEmptyState>

      <CatalogPagination
        :page="listData.page"
        :total-pages="listData.total_pages"
        :prev-to="buildBrowseLocation({ page: listData.page - 1 })"
        :next-to="buildBrowseLocation({ page: listData.page + 1 })"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
import { BROWSE_TOPIC_CHIPS } from '~/constants/browse-api'
import { articleSummaryToCatalogRecord } from '~/utils/articleCatalog'

const {
  taxonClass,
  taxonOrder,
  family,
  genus,
  topic,
  listQuery,
  buildBrowseLocation,
} = useBrowseQuery()

const facetQuery = computed(() => ({
  taxon_class: taxonClass.value,
  taxon_order: taxonOrder.value,
  family: family.value,
}))

const { data: facetData, pending: facetsPending } = await useBrowseTaxonomyFacets(facetQuery)
const { data: listData, pending: listPending, error: listError } = await useArticleList(listQuery)

const showListLoading = computed(() => listPending.value && listData.value == null)

const catalogRows = computed(() =>
  (listData.value?.items ?? []).map(articleSummaryToCatalogRecord),
)

const hasActiveFilters = computed(() =>
  Boolean(taxonClass.value || taxonOrder.value || family.value || genus.value || topic.value),
)

const activeFilterSummary = computed(() => {
  const parts: string[] = []
  if (taxonClass.value)
    parts.push(taxonClass.value)
  if (taxonOrder.value)
    parts.push(taxonOrder.value)
  if (family.value)
    parts.push(family.value)
  if (genus.value)
    parts.push(genus.value)
  if (topic.value) {
    const chip = BROWSE_TOPIC_CHIPS.find(c => c.slug === topic.value)
    parts.push(chip?.name_zh ?? topic.value)
  }
  return parts.length ? parts.join(' › ') : ''
})

useSiteSeo({
  title: '百科浏览',
  description: '按科学分类与专题浏览已发布的花卉百科条目。',
})
</script>
