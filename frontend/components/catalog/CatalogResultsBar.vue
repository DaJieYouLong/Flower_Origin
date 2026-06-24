<template>
  <div class="flex flex-wrap items-center justify-between gap-3 text-sm text-ink-muted">
    <p class="min-w-0">
      共 <span class="font-medium text-ink">{{ total }}</span> 条
      <template v-if="totalPages > 1">
        <span aria-hidden="true"> · </span>
        第 {{ page }}/{{ totalPages }} 页
      </template>
      <template v-if="context">
        <span aria-hidden="true"> · </span>
        <span class="text-ink-muted">{{ context }}</span>
      </template>
    </p>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </div>
</template>

<script setup lang="ts">
withDefaults(
  defineProps<{
    total: number
    page?: number
    totalPages?: number
    context?: string
  }>(),
  {
    page: 1,
    totalPages: 1,
    context: '',
  },
)
</script>
