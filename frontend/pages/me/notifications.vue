<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">通知中心</h1>
    <p class="text-sm leading-relaxed text-ink-muted">占位：对齐 FR-UGC-07。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

useSiteSeo({
  title: '通知',
  robots: 'noindex, nofollow',
})
</script>
