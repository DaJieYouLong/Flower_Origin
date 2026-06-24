<template>
  <section aria-labelledby="calendar-month-heading" class="space-y-3">
    <h2 id="calendar-month-heading" class="catalog-section-label">
      月份
    </h2>

    <div class="mt-3 grid grid-cols-4 gap-2 sm:grid-cols-6 lg:grid-cols-12">
      <NuxtLink
        v-for="m in months"
        :key="m.value"
        :to="buildCalendarLocation({ season: undefined, month: m.value, page: 1 })"
        replace
        class="flex min-h-14 flex-col items-center justify-center rounded-lg border px-1.5 py-2 text-center transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
        :class="monthLinkClass(m.value)"
        :aria-current="isActiveMonth(m.value) ? 'true' : undefined"
      >
        <span class="text-base font-semibold tabular-nums">{{ m.value }}</span>
        <span class="mt-0.5 text-[10px] text-ink-muted">{{ m.label }}</span>
      </NuxtLink>
    </div>
  </section>
</template>

<script setup lang="ts">
const MONTH_LABELS = [
  '一月', '二月', '三月', '四月', '五月', '六月',
  '七月', '八月', '九月', '十月', '十一月', '十二月',
] as const

const { month, season, buildCalendarLocation } = useCalendarQuery()

const months = computed(() =>
  MONTH_LABELS.map((label, index) => ({ value: index + 1, label })),
)

function isActiveMonth(value: number) {
  return !season.value && month.value === value
}

function monthLinkClass(value: number) {
  if (isActiveMonth(value)) {
    return 'border-primary bg-primary-muted/40 text-ink shadow-sm ring-2 ring-primary/30'
  }
  return 'border-edge bg-surface-elevated text-ink-muted hover:border-primary/50 hover:text-primary'
}
</script>
