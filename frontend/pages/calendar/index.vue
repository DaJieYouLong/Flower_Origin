<template>
  <div class="catalog-page pb-20">
    <CatalogPageHeading :title="pageTitle" :subtitle="`${year} 年`" />

    <section class="catalog-filter-panel space-y-5" aria-label="花期筛选">
      <CatalogCalendarMonthGrid />

      <div class="flex flex-wrap gap-2 border-t border-edge/80 pt-4">
        <NuxtLink
          :to="buildCalendarLocation({ season: undefined, month: month, page: 1 })"
          replace
          :class="!season ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          按月
        </NuxtLink>
        <NuxtLink
          v-for="s in seasonOptions"
          :key="s"
          :to="buildCalendarLocation({ season: s, page: 1 })"
          replace
          :class="season === s ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
        >
          {{ s }}季
        </NuxtLink>
      </div>
    </section>

    <div
      v-if="listPending"
      class="py-16 text-center text-sm text-ink-muted"
      role="status"
    >
      加载中…
    </div>

    <CatalogEmptyState
      v-else-if="listError"
      title="加载失败"
      description="请稍后重试"
    />

    <template v-else-if="listData">
      <CatalogResultsBar
        :total="listData.total"
        :page="listData.page"
        :total-pages="listData.total_pages || 1"
        :context="listContext"
      />

      <div v-if="catalogRows.length" class="grid grid-cols-2 items-start gap-3 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5">
        <PlantCard
          v-for="row in catalogRows"
          :key="row.slug"
          :record="row"
          variant="portrait"
          layout="compact"
          image-ratio="grid"
          show-compare
        />
      </div>

      <CatalogEmptyState
        v-else
        title="暂无条目"
        description="切换月份或季节试试"
      />

      <CatalogPagination
        :page="listData.page"
        :total-pages="listData.total_pages"
        :prev-to="buildCalendarLocation({ page: listData.page - 1 })"
        :next-to="buildCalendarLocation({ page: listData.page + 1 })"
      />
    </template>
  </div>
</template>

<script setup lang="ts">
import { calendarArticleToCatalogRecord } from '~/utils/articleCatalog'

const { season, month, listQuery, buildCalendarLocation, seasonOptions } = useCalendarQuery()
const { data: listData, pending: listPending, error: listError } = await useCalendarArticleList(listQuery)

const year = computed(() => new Date().getFullYear())

const catalogRows = computed(() =>
  (listData.value?.items ?? []).map(calendarArticleToCatalogRecord),
)

const pageTitle = computed(() =>
  season.value ? `${season.value}季` : `${month.value}月`,
)

const listContext = computed(() =>
  season.value ? '按季节' : '按月份',
)

useSiteSeo({
  title: computed(() => season.value ? `花历 · ${season.value}季` : `花历 · ${month.value}月`),
  description: computed(() =>
    season.value
      ? `按${season.value}季花期浏览已发布花卉条目。`
      : `按${month.value}月花期浏览已发布花卉条目。`,
  ),
})
</script>
