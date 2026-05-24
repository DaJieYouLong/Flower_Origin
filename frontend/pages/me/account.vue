<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">帐户与安全</h1>
    <p class="text-sm leading-relaxed text-ink-muted">占位：表单 + 邮箱校验将按 OpenAPI 接入。</p>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

useSiteSeo({
  title: '帐户与安全',
  robots: 'noindex, nofollow',
})
</script>
