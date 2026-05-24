<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">我的笔记</h1>
    <p class="text-sm leading-relaxed text-ink-muted">占位：笔记编辑器与条目关联。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

useSiteSeo({
  title: '我的笔记',
  robots: 'noindex, nofollow',
})
</script>
