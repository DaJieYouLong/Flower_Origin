<template>
  <div class="space-y-10 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute right-0 top-0 h-36 w-2/3 bg-gradient-to-bl from-primary-muted/40 via-transparent to-transparent"
        aria-hidden="true"
      />
      <div class="relative max-w-prose border-l-[3px] border-primary pl-6 sm:pl-8">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          图鉴 · FR-ATLAS-03
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          花期与形态筛选
        </h1>
        <p class="mt-4 text-base leading-relaxed text-ink-muted">
          组合条件须可书签分享（《前端路由》§2.3）；<code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">md</code> 以下用折叠面板收起筛选。
          当前结果为五章策展占位；更多形态枚举与筛选 AND/OR：<strong class="font-medium text-ink">暂缺</strong>（参见 SRS §7.5.2 及技术设计）。
        </p>
      </div>
    </header>

    <div class="grid gap-8 lg:grid-cols-[minmax(0,17.5rem)_minmax(0,1fr)] lg:gap-10">
      <aside
        class="hidden h-fit flex-col rounded-2xl border border-edge bg-surface-elevated/95 p-5 shadow-sm ring-1 ring-edge/60 lg:flex"
        aria-label="图鉴筛选"
      >
        <AtlasFilterForm />
      </aside>

      <details class="group rounded-2xl border border-edge bg-surface-elevated/95 lg:hidden">
        <summary
          class="flex min-h-[48px] cursor-pointer list-none items-center justify-between gap-4 px-4 py-3 text-sm font-semibold text-ink marker:content-none [&::-webkit-details-marker]:hidden"
        >
          筛选条件
          <span class="rounded-full bg-primary-muted/55 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wide text-primary">展开</span>
        </summary>
        <div class="border-t border-edge p-4">
          <AtlasFilterForm />
        </div>
      </details>

      <div class="min-w-0 space-y-6">
        <div class="flex flex-wrap items-end justify-between gap-4 border-b border-edge pb-4">
          <div>
            <p class="text-xs font-semibold uppercase tracking-[0.16em] text-ink-muted">
              占位结果集
            </p>
            <p class="mt-2 text-lg font-semibold text-ink">
              {{ filteredPlants.length }} 条物种卡片
              <span
                v-if="filteredPlants.length < CURATED_CATALOG.length && filteredPlants.length > 0"
                class="ml-2 text-sm font-normal text-ink-muted"
              >（已收窄）</span>
            </p>
          </div>
          <button
            v-if="hasActiveFilters"
            type="button"
            class="min-h-[44px] shrink-0 rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink transition hover:border-primary hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            @click="resetFilters"
          >
            重置筛选
          </button>
        </div>

        <div v-if="filteredPlants.length" class="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
          <CatalogPlantCard
            v-for="row in filteredPlants"
            :key="row.slug"
            :record="row"
            variant="atlas"
          />
        </div>
        <div
          v-else
          class="rounded-2xl border border-dashed border-edge bg-surface-elevated/70 px-6 py-16 text-center"
        >
          <p class="text-base font-medium text-ink">
            无符合当前筛选的占位条目
          </p>
          <p class="mx-auto mt-3 max-w-md text-sm leading-relaxed text-ink-muted">
            策展库仅五种花卉；可重置筛选或弱化条件（降级引导精神见 FR-SEARCH-04）。
          </p>
          <button
            type="button"
            class="mt-8 inline-flex min-h-11 items-center rounded-xl bg-primary px-6 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
            @click="resetFilters"
          >
            重置筛选
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  CURATED_CATALOG,
  queryParamStr,
  BLOOM_SEASON_OPTIONS,
  PLANT_HABIT_FILTER_OPTIONS,
} from '~/constants/curated-catalog'

const route = useRoute()

const selectedSeason = computed(() => {
  const s = queryParamStr(route.query.season)
  return s && BLOOM_SEASON_OPTIONS.includes(s as (typeof BLOOM_SEASON_OPTIONS)[number]) ? s : undefined
})

const selectedHabit = computed(() => {
  const h = queryParamStr(route.query.habit)
  return h && (PLANT_HABIT_FILTER_OPTIONS as readonly string[]).includes(h) ? h : undefined
})

const hasActiveFilters = computed(() => !!(selectedSeason.value || selectedHabit.value))

const filteredPlants = computed(() => {
  let list = [...CURATED_CATALOG]
  const s = selectedSeason.value
  const h = selectedHabit.value
  if (s)
    list = list.filter(row => row.bloomSeasonTags.includes(s))
  if (h)
    list = list.filter(row => row.plantHabit === h)
  return list
})

function resetFilters() {
  void navigateTo({ path: '/atlas', query: {} }, { replace: true })
}

useSiteSeo({
  title: '图鉴',
  description: '按花期与植株形态筛选植物图鉴；五种策展占位，完整筛选与分页待 API。',
})
</script>
