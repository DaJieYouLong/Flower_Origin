<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">我的收藏</h1>
    <p class="text-sm leading-relaxed text-ink-muted">占位：条目卡片列表稍后通过 API 分页。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

useSiteSeo({
  title: '我的收藏',
  robots: 'noindex, nofollow',
})
</script>
