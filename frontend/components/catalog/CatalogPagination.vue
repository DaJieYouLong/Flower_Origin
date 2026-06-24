<template>
  <nav
    v-if="totalPages > 1"
    class="flex flex-wrap items-center justify-center gap-2 pt-2"
    aria-label="分页"
  >
    <NuxtLink
      v-if="page > 1"
      :to="prevTo"
      replace
      class="ui-btn-secondary ui-btn-sm"
    >
      上一页
    </NuxtLink>
    <span class="rounded-lg px-3 py-1.5 text-sm tabular-nums text-ink-muted">
      {{ page }} / {{ totalPages }}
    </span>
    <NuxtLink
      v-if="page < totalPages"
      :to="nextTo"
      replace
      class="ui-btn-secondary ui-btn-sm"
    >
      下一页
    </NuxtLink>
  </nav>
</template>

<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'

defineProps<{
  page: number
  totalPages: number
  prevTo: RouteLocationRaw
  nextTo: RouteLocationRaw
}>()
</script>
