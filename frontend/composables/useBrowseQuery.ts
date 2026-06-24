import { queryParamStr } from '~/constants/curated-catalog'
import type { BrowseListQuery } from '~/types/api'

const DEFAULT_PAGE_SIZE = 20

function parsePositiveInt(raw: string | undefined, fallback: number) {
  if (!raw)
    return fallback
  const n = Number.parseInt(raw, 10)
  return Number.isFinite(n) && n > 0 ? n : fallback
}

export function useBrowseQuery() {
  const route = useRoute()

  const page = computed(() => parsePositiveInt(queryParamStr(route.query.page), 1))
  const pageSize = computed(() => parsePositiveInt(queryParamStr(route.query.page_size), DEFAULT_PAGE_SIZE))
  const taxonClass = computed(() => queryParamStr(route.query.taxon_class))
  const taxonOrder = computed(() => queryParamStr(route.query.taxon_order))
  const family = computed(() => queryParamStr(route.query.family))
  const genus = computed(() => queryParamStr(route.query.genus))
  const topic = computed(() => queryParamStr(route.query.topic) ?? queryParamStr(route.query.tag))

  const listQuery = computed((): BrowseListQuery => ({
    page: page.value,
    page_size: pageSize.value,
    ...(taxonClass.value ? { taxon_class: taxonClass.value } : {}),
    ...(taxonOrder.value ? { taxon_order: taxonOrder.value } : {}),
    ...(family.value ? { family: family.value } : {}),
    ...(genus.value ? { genus: genus.value } : {}),
    ...(topic.value ? { topic: topic.value } : {}),
  }))

  const taxonomyBreadcrumb = computed(() => {
    const parts: { label: string, query: Partial<BrowseListQuery> }[] = []
    if (taxonClass.value) {
      parts.push({
        label: taxonClass.value,
        query: {
          taxon_class: taxonClass.value,
          taxon_order: undefined,
          family: undefined,
          genus: undefined,
        },
      })
    }
    if (taxonOrder.value) {
      parts.push({
        label: taxonOrder.value,
        query: {
          taxon_class: taxonClass.value,
          taxon_order: taxonOrder.value,
          family: undefined,
          genus: undefined,
        },
      })
    }
    if (family.value) {
      parts.push({
        label: family.value,
        query: {
          taxon_class: taxonClass.value,
          taxon_order: taxonOrder.value,
          family: family.value,
          genus: undefined,
        },
      })
    }
    if (genus.value) {
      parts.push({
        label: genus.value,
        query: {
          taxon_class: taxonClass.value,
          taxon_order: taxonOrder.value,
          family: family.value,
          genus: genus.value,
        },
      })
    }
    return parts
  })

  const taxonomyDepth = computed(() => taxonomyBreadcrumb.value.length)

  const taxonomyBackLocation = computed(() => {
    if (genus.value) {
      return buildBrowseLocation({
        genus: undefined,
        page: 1,
      })
    }
    if (family.value) {
      return buildBrowseLocation({
        family: undefined,
        genus: undefined,
        page: 1,
      })
    }
    if (taxonOrder.value) {
      return buildBrowseLocation({
        taxon_order: undefined,
        family: undefined,
        genus: undefined,
        page: 1,
      })
    }
    if (taxonClass.value) {
      return buildBrowseLocation({
        taxon_class: undefined,
        taxon_order: undefined,
        family: undefined,
        genus: undefined,
        page: 1,
      })
    }
    return buildBrowseLocation({ page: 1 })
  })

  const taxonomyClearLocation = computed(() =>
    buildBrowseLocation({
      taxon_class: undefined,
      taxon_order: undefined,
      family: undefined,
      genus: undefined,
      page: 1,
    }),
  )

  function buildBrowseLocation(overrides: Partial<BrowseListQuery> = {}) {
    const merged: BrowseListQuery = { ...listQuery.value, ...overrides, page: overrides.page ?? 1 }
    const query: Record<string, string> = {}
    if (merged.page > 1)
      query.page = String(merged.page)
    if (merged.page_size !== DEFAULT_PAGE_SIZE)
      query.page_size = String(merged.page_size)
    if (merged.taxon_class)
      query.taxon_class = merged.taxon_class
    if (merged.taxon_order)
      query.taxon_order = merged.taxon_order
    if (merged.family)
      query.family = merged.family
    if (merged.genus)
      query.genus = merged.genus
    if (merged.topic)
      query.topic = merged.topic
    return { path: '/browse' as const, query }
  }

  return {
    page,
    pageSize,
    taxonClass,
    taxonOrder,
    family,
    genus,
    topic,
    taxonomyBreadcrumb,
    taxonomyDepth,
    taxonomyBackLocation,
    taxonomyClearLocation,
    listQuery,
    buildBrowseLocation,
  }
}
