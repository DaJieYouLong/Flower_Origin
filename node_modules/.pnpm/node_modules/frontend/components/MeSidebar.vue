<template>
  <nav aria-label="个人中心导航" class="w-full shrink-0 md:w-48">
    <p class="text-xs uppercase tracking-wide text-ink-muted">个人中心</p>
    <ul class="mt-4 flex gap-3 overflow-auto pb-2 text-sm md:flex-col md:gap-1 md:overflow-visible md:pb-0">
      <li v-for="item in links" :key="item.to">
        <NuxtLink
          :to="item.to"
          class="relative block whitespace-nowrap rounded-lg px-2 py-2 text-ink-muted ring-1 ring-transparent hover:bg-primary-muted/40 hover:text-ink md:py-2"
          active-class="!bg-primary-muted/60 !text-ink md:border-l md:border-transparent md:bg-transparent md:!ring-1 md:!ring-edge"
        >
          {{ item.label }}
        </NuxtLink>
      </li>
    </ul>
  </nav>
</template>

<script setup lang="ts">
const { links } = useMeNavLinks()
</script>
