<template>
  <div class="rounded-xl border border-dashed border-edge bg-surface-elevated/60 px-4 py-12 text-center">
    <p class="text-sm font-medium text-ink">
      {{ title }}
    </p>
    <p v-if="description" class="mt-2 text-sm text-ink-muted">
      {{ description }}
    </p>
    <div v-if="$slots.actions" class="mt-5 flex flex-wrap justify-center gap-2">
      <slot name="actions" />
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  description?: string
}>()
</script>
