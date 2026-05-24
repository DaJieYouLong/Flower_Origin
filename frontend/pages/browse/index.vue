<template>
  <div class="space-y-10 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute -left-14 top-10 h-40 w-40 rounded-full bg-primary-muted/50 blur-3xl"
        aria-hidden="true"
      />
      <div
        class="pointer-events-none absolute -right-6 -bottom-14 h-48 w-48 rounded-full bg-primary/12 blur-3xl"
        aria-hidden="true"
      />
      <div class="relative border-l-[3px] border-primary pl-6 sm:pl-8">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          百科浏览 · FR-BROWSE-01
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          按策展导读浏览条目
        </h1>
        <p class="mt-4 max-w-prose text-base leading-relaxed text-ink-muted">
          正式环境将按类目、标签分页列表与 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">page</code> query 守恒（见《前端路由》§2.2）。
          当前仅展示站内首页五章策展花卉作版面与动线占位；其余条目标签、排序与分页接口：<strong class="font-medium text-ink">暂缺</strong>。
        </p>
      </div>
    </header>

    <section aria-labelledby="browse-filter-heading">
      <h2 id="browse-filter-heading" class="sr-only">
        策展分组筛选
      </h2>
      <div class="flex flex-wrap items-center gap-2 sm:gap-3">
        <span class="w-full shrink-0 text-xs font-semibold uppercase tracking-[0.16em] text-ink-muted sm:w-auto">
          栽培意向（占位 chips）
        </span>
        <NuxtLink
          v-for="chip in thermalChips"
          :key="chip.value"
          :to="{ path: '/browse', query: chip.query }"
          replace
          class="inline-flex min-h-[44px] items-center rounded-full px-4 py-2 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          :class="
            activeThermal === chip.value
              ? 'bg-primary text-[rgb(40_45_38)] shadow-sm ring-2 ring-primary/40'
              : 'bg-surface-elevated text-ink-muted ring-1 ring-edge hover:text-primary hover:ring-primary/35'
          "
        >
          {{ chip.label }}
        </NuxtLink>
      </div>
    </section>

    <div
      class="rounded-xl border border-dashed border-edge bg-primary-muted/[0.12] px-4 py-3 text-sm leading-relaxed text-ink-muted"
    >
      共展示 <strong class="font-medium text-ink">{{ filteredCatalog.length }}</strong> 条条目占位；
      列表排序、服务端分页与高亮摘要：<strong class="font-medium text-ink">暂缺</strong>（接上 OpenAPI 后移除本提示）。
    </div>

    <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
      <CatalogPlantCard
        v-for="row in filteredCatalog"
        :key="row.slug"
        :record="row"
        variant="browse"
      />
    </div>

    <p v-if="filteredCatalog.length === 0" class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted">
      筛选结果为空——当前策展库仅有五种花卉，请切换到「全部」或其他分组试试。
      <NuxtLink class="mt-4 inline-block font-medium text-primary underline-offset-4 hover:underline" to="/browse" replace>
        清空筛选
      </NuxtLink>
    </p>
  </div>
</template>

<script setup lang="ts">
import {
  CURATED_CATALOG,
  type BrowseThermalGroup,
  queryParamStr,
} from '~/constants/curated-catalog'

const route = useRoute()

const activeThermal = computed((): BrowseThermalGroup => {
  const raw = queryParamStr(route.query.filter)?.toLowerCase()
  if (raw === 'cool' || raw === 'warm')
    return raw
  return 'all'
})

const thermalChips: { label: string; value: BrowseThermalGroup; query: Record<string, string | undefined> }[] = [
  { label: '全部', value: 'all', query: {} },
  { label: '冷凉适应性', value: 'cool', query: { filter: 'cool' } },
  { label: '温暖 / 盆栽', value: 'warm', query: { filter: 'warm' } },
]

const filteredCatalog = computed(() => {
  if (activeThermal.value === 'all')
    return [...CURATED_CATALOG]
  return CURATED_CATALOG.filter((row) => row.browseThermal === activeThermal.value)
})

useSiteSeo({
  title: '百科浏览',
  description: '按类目与标签浏览花卉条目；策展占位五条，OpenAPI 列表上线后对齐分页与守恒 query。',
})
</script>
