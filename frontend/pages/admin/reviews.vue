<template>
  <div class="space-y-4">
    <h1 class="text-2xl font-semibold text-ink">审核队列占位</h1>
    <p class="max-w-xl text-sm text-ink-muted">稍后串接工单流与 ISR 失效钩子。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

useSiteSeo({
  title: '审核队列',
  robots: 'noindex, nofollow',
})
</script>
