<template>
  <div
    v-if="count > 0 && !isCompareRoute"
    class="fixed inset-x-0 bottom-0 z-40 border-t border-edge bg-surface-base/95 px-3 py-3 shadow-[0_-8px_32px_-8px_rgb(62_53_53/0.2)] backdrop-blur sm:px-5"
    role="region"
    aria-label="对比栏"
  >
    <div class="mx-auto flex max-w-screen-2xl flex-wrap items-center justify-between gap-3">
      <div class="flex min-w-0 flex-1 flex-wrap items-center gap-2">
        <span class="text-xs font-semibold uppercase tracking-wide text-ink-muted">对比</span>
        <span
          v-for="item in items"
          :key="item.slug"
          class="inline-flex max-w-[10rem] items-center gap-1 truncate rounded-full bg-primary-muted/50 px-3 py-1 text-sm font-medium text-ink"
        >
          {{ item.title_zh }}
          <button
            type="button"
            class="ml-0.5 inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-full text-ink-muted transition-colors hover:bg-edge/70 hover:text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            :aria-label="`移除 ${item.title_zh}`"
            @click="remove(item.slug)"
          >
            ×
          </button>
        </span>
        <span v-if="count < COMPARE_MAX" class="text-xs text-ink-muted">
          还可选 {{ COMPARE_MAX - count }} 条
        </span>
      </div>
      <div class="flex shrink-0 items-center gap-2">
        <button
          type="button"
          class="ui-btn-secondary ui-btn-sm"
          @click="clear"
        >
          清空
        </button>
        <NuxtLink
          :to="comparePath()"
          class="ui-btn-primary ui-btn-sm"
        >
          {{ count >= 2 ? '开始对比' : '查看对比栏' }}
        </NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
const { items, count, remove, clear, comparePath, COMPARE_MAX } = useCompareSelection()

const isCompareRoute = computed(() => route.path === '/compare')
</script>
