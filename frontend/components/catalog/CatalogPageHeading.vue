<template>
  <header class="flex flex-wrap items-end justify-between gap-3 border-b border-edge pb-4">
    <div class="min-w-0">
      <h1 class="text-2xl font-semibold tracking-tight text-ink sm:text-[1.75rem]">
        {{ title }}
      </h1>
      <p v-if="subtitle" class="mt-1 text-sm text-ink-muted">
        {{ subtitle }}
      </p>
    </div>
    <div v-if="$slots.actions" class="flex shrink-0 flex-wrap items-center gap-2">
      <slot name="actions" />
    </div>
  </header>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  subtitle?: string
}>()
</script>
