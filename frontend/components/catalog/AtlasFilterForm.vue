<template>
  <div class="space-y-8">
    <div>
      <h3 class="text-sm font-semibold text-ink">
        花期季节标签
      </h3>
      <p class="mt-1 text-xs leading-relaxed text-ink-muted">
        对应 API query <code class="rounded bg-primary-muted/25 px-1">bloom_season</code>（多选 OR）；主花期月份区间在卡片中展示。
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <NuxtLink
          :to="buildAtlasLocation({ page: 1, bloom_season: undefined })"
          replace
          class="filter-chip"
          :class="!activeSeason ? 'filter-chip-on' : 'filter-chip-off'"
        >
          全部季节
        </NuxtLink>
        <NuxtLink
          v-for="s in BLOOM_SEASON_OPTIONS"
          :key="s"
          :to="buildAtlasLocation({ page: 1, bloom_season: [s] })"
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
        对应 API query <code class="rounded bg-primary-muted/25 px-1">plant_habit</code>；与花期标签组合为 AND。
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <NuxtLink
          :to="buildAtlasLocation({ page: 1, plant_habit: undefined })"
          replace
          class="filter-chip"
          :class="!activeHabit ? 'filter-chip-on' : 'filter-chip-off'"
        >
          全部生活型
        </NuxtLink>
        <NuxtLink
          v-for="h in PLANT_HABIT_FILTER_OPTIONS"
          :key="h"
          :to="buildAtlasLocation({ page: 1, plant_habit: h })"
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
    </div>

    <NuxtLink
      :to="buildAtlasLocation({ page: 1, bloom_season: undefined, plant_habit: undefined })"
      replace
      class="flex w-full min-h-11 items-center justify-center rounded-xl border border-edge bg-surface-base text-sm font-medium text-ink transition hover:border-primary hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
    >
      重置筛选
    </NuxtLink>
  </div>
</template>

<script setup lang="ts">
import {
  BLOOM_SEASON_OPTIONS,
  PLANT_HABIT_FILTER_OPTIONS,
} from '~/constants/curated-catalog'

const { bloomSeason, plantHabit, buildAtlasLocation } = useAtlasQuery()

const activeSeason = computed(() => bloomSeason.value[0])

const activeHabit = computed(() => plantHabit.value)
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
