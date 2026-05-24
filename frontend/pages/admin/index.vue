<template>
  <div class="space-y-4">
    <h1 class="text-2xl font-semibold text-ink">仪表盘占位</h1>
    <p class="max-w-xl text-sm text-ink-muted">后续挂载 Naive UI StatCard、队列长度等 KPI。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

useSiteSeo({
  title: '仪表盘',
  robots: 'noindex, nofollow',
})
</script>
