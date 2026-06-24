<template>
  <div>
    <p class="catalog-section-label">
      {{ label }}
    </p>
    <div class="mt-2 flex flex-wrap gap-2">
      <NuxtLink
        v-for="option in options"
        :key="option"
        :to="toForOption(option)"
        replace
        :class="active === option ? 'ui-chip-on ui-chip-sm' : 'ui-chip-off ui-chip-sm'"
      >
        {{ option }}
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { RouteLocationRaw } from 'vue-router'

defineProps<{
  label: string
  options: string[]
  active?: string
  toForOption: (option: string) => RouteLocationRaw
}>()
</script>
