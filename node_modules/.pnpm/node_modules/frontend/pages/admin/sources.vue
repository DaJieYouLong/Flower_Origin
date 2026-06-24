<template>
  <div class="space-y-4">
    <h1 class="text-2xl font-semibold text-ink">数据来源</h1>
    <p class="text-sm text-ink-muted">管理条目引用与来源信息。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

useSiteSeo({
  title: '数据来源',
  robots: 'noindex, nofollow',
})
</script>
