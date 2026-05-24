<template>
  <div class="space-y-4">
    <h1 class="text-2xl font-semibold text-ink">条目管理占位</h1>
    <p class="max-w-xl text-sm text-ink-muted">接入 Admin DataTable（Naive UI）与 OpenAPI mutation。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'admin', middleware: 'admin' })

useSiteSeo({
  title: '条目管理',
  robots: 'noindex, nofollow',
})
</script>
