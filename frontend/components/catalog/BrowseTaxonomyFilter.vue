<template>
  <section aria-labelledby="browse-taxonomy-heading" class="space-y-3">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <h2 id="browse-taxonomy-heading" class="catalog-section-label">
        分类
      </h2>
      <div
        v-if="taxonomyDepth"
        class="flex shrink-0 flex-wrap items-center gap-2"
      >
        <NuxtLink
          :to="taxonomyBackLocation"
          replace
          class="ui-btn-ghost ui-btn-sm"
        >
          ← 上一级
        </NuxtLink>
        <NuxtLink
          :to="taxonomyClearLocation"
          replace
          class="ui-btn-ghost ui-btn-sm"
        >
          清除
        </NuxtLink>
      </div>
    </div>

    <nav
      v-if="taxonomyBreadcrumb.length"
      class="-mx-1 flex items-center gap-2 overflow-x-auto px-1 pb-0.5"
      aria-label="当前分类路径"
    >
      <NuxtLink
        :to="taxonomyClearLocation"
        replace
        class="ui-chip-off ui-chip-sm shrink-0"
      >
        全部
      </NuxtLink>
      <template v-for="(crumb, index) in taxonomyBreadcrumb" :key="`${crumb.label}-${index}`">
        <span class="shrink-0 text-xs text-ink-muted" aria-hidden="true">›</span>
        <NuxtLink
          v-if="index < taxonomyBreadcrumb.length - 1"
          :to="buildBrowseLocation({ ...crumb.query, page: 1 })"
          replace
          class="ui-chip-off ui-chip-sm max-w-[10rem] shrink-0 truncate"
          :title="crumb.label"
        >
          {{ crumb.label }}
        </NuxtLink>
        <span
          v-else
          class="ui-chip-on ui-chip-sm max-w-[12rem] shrink-0 truncate"
          :title="crumb.label"
          aria-current="location"
        >
          {{ crumb.label }}
        </span>
      </template>
    </nav>

    <div v-if="showFacetsLoading" class="text-xs text-ink-muted">
      加载中…
    </div>

    <div v-else>
      <CatalogBrowseTaxonomyRow
        v-if="activeTaxonomyRow"
        :label="activeTaxonomyRow.label"
        :options="activeTaxonomyRow.options"
        :active="activeTaxonomyRow.active"
        :to-for-option="activeTaxonomyRow.toForOption"
      />
      <p
        v-else-if="taxonomyDepth"
        class="text-xs text-ink-muted"
      >
        已选到最细分类；可点面包屑或「上一级」调整。
      </p>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'
import type { BrowseTaxonomyFacets } from '~/constants/browse-api'

const props = defineProps<{
  facetData: BrowseTaxonomyFacets | null
  facetsPending: boolean
}>()

const showFacetsLoading = computed(() => props.facetsPending && props.facetData == null)

const {
  taxonClass,
  taxonOrder,
  family,
  genus,
  taxonomyBreadcrumb,
  taxonomyDepth,
  taxonomyBackLocation,
  taxonomyClearLocation,
  buildBrowseLocation,
} = useBrowseQuery()

/** 同一时间只展示一层待选 chips，已选路径由面包屑承载 */
const activeTaxonomyRow = computed(() => {
  const data = props.facetData
  if (!data)
    return null

  if (!taxonClass.value && data.taxon_class?.length) {
    return {
      label: '纲',
      options: data.taxon_class,
      active: undefined as string | undefined,
      toForOption: (option: string): RouteLocationRaw =>
        buildBrowseLocation({ taxon_class: option, taxon_order: undefined, family: undefined, genus: undefined, page: 1 }),
    }
  }

  if (taxonClass.value && !taxonOrder.value && data.taxon_order?.length) {
    return {
      label: '目',
      options: data.taxon_order,
      active: undefined,
      toForOption: (option: string): RouteLocationRaw =>
        buildBrowseLocation({ taxon_order: option, family: undefined, genus: undefined, page: 1 }),
    }
  }

  if (taxonOrder.value && !family.value && data.family?.length) {
    return {
      label: '科',
      options: data.family,
      active: undefined,
      toForOption: (option: string): RouteLocationRaw =>
        buildBrowseLocation({ family: option, genus: undefined, page: 1 }),
    }
  }

  if (family.value && data.genus?.length) {
    return {
      label: '属',
      options: data.genus,
      active: genus.value || undefined,
      toForOption: (option: string): RouteLocationRaw =>
        buildBrowseLocation({ genus: option, page: 1 }),
    }
  }

  return null
})
</script>
