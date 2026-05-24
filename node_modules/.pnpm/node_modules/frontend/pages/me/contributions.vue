<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">我的贡献</h1>
    <p class="text-sm leading-relaxed text-ink-muted">占位：对齐 UGC、`Idempotency-Key` POST 等在 docs §4。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

useSiteSeo({
  title: '我的贡献',
  robots: 'noindex, nofollow',
})
</script>
