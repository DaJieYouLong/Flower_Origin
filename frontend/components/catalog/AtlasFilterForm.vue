<template>
  <div class="space-y-8">
    <div>
      <h3 class="text-sm font-semibold text-ink">
        花期季节标签
      </h3>
      <p class="mt-1 text-xs leading-relaxed text-ink-muted">
        对应 SRS §7.5.1 <code class="rounded bg-primary-muted/25 px-1">bloom_season_tags</code>；主花期月份区间与跨年展示：
        <span class="font-medium text-ink">{{ CATALOG_FIELD_MISSING }}</span>
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <NuxtLink
          :to="{ path: '/atlas', query: mergeAtlasQuery({ season: null }) }"
          replace
          class="filter-chip"
          :class="!activeSeason ? 'filter-chip-on' : 'filter-chip-off'"
        >
          全部季节
        </NuxtLink>
        <NuxtLink
          v-for="s in BLOOM_SEASON_OPTIONS"
          :key="s"
          :to="{ path: '/atlas', query: mergeAtlasQuery({ season: s }) }"
          replace
          class="filter-chip"
          :class="activeSeason === s ? 'filter-chip-on' : 'filter-chip-off'"
        >
          {{ s }}
        </NuxtLink>
      </div>
    </div>

    <div>
      <h3 class="text-sm font-semibold text-ink">
        生活型（单选）
      </h3>
      <p class="mt-1 text-xs leading-relaxed text-ink-muted">
        对应 §7.5.2 <code class="rounded bg-primary-muted/25 px-1">plant_habit</code>；叶序 / 花序 / 花色等筛选项：
        <span class="font-medium text-ink">{{ CATALOG_FIELD_MISSING }}</span>
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <NuxtLink
          :to="{ path: '/atlas', query: mergeAtlasQuery({ habit: null }) }"
          replace
          class="filter-chip"
          :class="!activeHabit ? 'filter-chip-on' : 'filter-chip-off'"
        >
          全部生活型
        </NuxtLink>
        <NuxtLink
          v-for="h in PLANT_HABIT_FILTER_OPTIONS"
          :key="h"
          :to="{ path: '/atlas', query: mergeAtlasQuery({ habit: h }) }"
          replace
          class="filter-chip"
          :class="activeHabit === h ? 'filter-chip-on' : 'filter-chip-off'"
        >
          {{ h }}
        </NuxtLink>
      </div>
    </div>

    <div class="rounded-lg border border-dashed border-edge bg-surface-base/80 p-3 text-xs leading-relaxed text-ink-muted">
      筛选变更使用 <code class="rounded bg-white/70 px-1">replace</code>，避免历史栈堆积（《前端路由》§2.3）。
      占位数据未做多字段 AND/OR；正式组合逻辑在技术设计收口后对齐。
    </div>

    <button
      type="button"
      class="w-full min-h-11 rounded-xl border border-edge bg-surface-base text-sm font-medium text-ink transition hover:border-primary hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
      @click="clearAll"
    >
      重置筛选
    </button>
  </div>
</template>

<script setup lang="ts">
import {
  BLOOM_SEASON_OPTIONS,
  CATALOG_FIELD_MISSING,
  PLANT_HABIT_FILTER_OPTIONS,
  queryParamStr,
} from '~/constants/curated-catalog'

const route = useRoute()

const activeSeason = computed(() => {
  const s = queryParamStr(route.query.season)
  return s && BLOOM_SEASON_OPTIONS.includes(s as (typeof BLOOM_SEASON_OPTIONS)[number])
    ? s
    : undefined
})

const activeHabit = computed(() => {
  const h = queryParamStr(route.query.habit)
  return h && (PLANT_HABIT_FILTER_OPTIONS as readonly string[]).includes(h) ? h : undefined
})

/** 写入 query 时使用 `replace`（由 NuxtLink 承担）；omit 字段表示沿用当前路由上的值 */
function mergeAtlasQuery(patch: Partial<{ season: string | null; habit: string | null }>): Record<string, string> {
  let s = queryParamStr(route.query.season)
  let h = queryParamStr(route.query.habit)

  if (Object.prototype.hasOwnProperty.call(patch, 'season')) {
    const v = patch.season
    s = typeof v === 'string' && v.trim() !== '' ? v.trim() : undefined
  }
  if (Object.prototype.hasOwnProperty.call(patch, 'habit')) {
    const v = patch.habit
    h = typeof v === 'string' && v.trim() !== '' ? v.trim() : undefined
  }

  const q: Record<string, string> = {}
  if (s)
    q.season = s
  if (h)
    q.habit = h
  return q
}

function clearAll() {
  void navigateTo({ path: '/atlas', query: {} }, { replace: true })
}
</script>

<style scoped>
.filter-chip {
  @apply inline-flex min-h-[40px] items-center rounded-full px-3.5 py-2 text-xs font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2;
}
.filter-chip-on {
  @apply bg-primary text-[rgb(40_45_38)] shadow-sm ring-2 ring-primary/35;
}
.filter-chip-off {
  @apply bg-surface-base text-ink-muted ring-1 ring-edge hover:text-primary hover:ring-primary/30;
}
</style>
