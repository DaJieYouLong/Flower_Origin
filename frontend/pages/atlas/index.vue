<template>
  <div class="catalog-page">
    <CatalogPageHeading title="图鉴">
      <template v-if="hasActiveFilters" #actions>
        <NuxtLink
          :to="buildAtlasLocation({
            page: 1,
            plant_habit: undefined,
            leaf_texture: undefined,
            leaf_persistence: undefined,
            display_roles: undefined,
            leaf_phylotaxy: undefined,
            leaf_shape_simple: undefined,
            inflorescence_type: undefined,
            flower_symmetry: undefined,
            flower_colors: undefined,
          })"
          replace
          class="ui-btn-ghost ui-btn-sm"
        >
          清除筛选
        </NuxtLink>
      </template>
    </CatalogPageHeading>

    <div class="grid gap-6 lg:grid-cols-[minmax(0,15rem)_minmax(0,1fr)] lg:gap-8">
      <aside
        class="catalog-filter-panel hidden lg:block"
        aria-label="图鉴筛选"
      >
        <CatalogAtlasFilterForm />
      </aside>

      <details class="catalog-filter-panel lg:hidden">
        <summary
          class="flex min-h-11 cursor-pointer list-none items-center justify-between gap-3 text-sm font-medium text-ink marker:content-none [&::-webkit-details-marker]:hidden"
        >
          筛选
          <span class="catalog-section-label">展开</span>
        </summary>
        <div class="mt-4 border-t border-edge pt-4">
          <CatalogAtlasFilterForm />
        </div>
      </details>

      <div class="min-w-0 space-y-5">
        <div
          v-if="listPending"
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
            :total-pages="listData.total_pages"
          />

          <div v-if="catalogRows.length" class="grid grid-cols-2 items-start gap-3 md:grid-cols-3 2xl:grid-cols-4">
            <PlantCard
              v-for="row in catalogRows"
              :key="row.slug"
              :record="row"
              variant="portrait"
              layout="full"
              image-ratio="grid"
              show-compare
            />
          </div>

          <CatalogEmptyState
            v-else
            title="无匹配条目"
          >
            <template #actions>
              <NuxtLink
                :to="buildAtlasLocation({
                  page: 1,
                  plant_habit: undefined,
                  leaf_texture: undefined,
                  leaf_persistence: undefined,
                  display_roles: undefined,
                  leaf_phylotaxy: undefined,
                  leaf_shape_simple: undefined,
                  inflorescence_type: undefined,
                  flower_symmetry: undefined,
                  flower_colors: undefined,
                })"
                replace
                class="ui-btn-secondary ui-btn-sm"
              >
                清除筛选
              </NuxtLink>
            </template>
          </CatalogEmptyState>

          <CatalogPagination
            :page="listData.page"
            :total-pages="listData.total_pages"
            :prev-to="buildAtlasLocation({ page: listData.page - 1 })"
            :next-to="buildAtlasLocation({ page: listData.page + 1 })"
          />
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { atlasArticleToCatalogRecord } from '~/utils/articleCatalog'

const { listQuery, hasActiveFilters, buildAtlasLocation } = useAtlasQuery()
const { data: listData, pending: listPending, error: listError } = await useAtlasArticleList(listQuery)

const catalogRows = computed(() =>
  (listData.value?.items ?? []).map(atlasArticleToCatalogRecord),
)

useSiteSeo({
  title: '图鉴',
  description: '按形态特征筛选植物图鉴。',
})
</script>
