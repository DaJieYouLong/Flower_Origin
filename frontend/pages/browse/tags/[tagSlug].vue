<script setup lang="ts">
const route = useRoute()

const tagSlug = computed(() => {
  const raw = route.params.tagSlug
  return typeof raw === 'string' && raw.trim().length ? raw.trim() : ''
})

await navigateTo(
  { path: '/browse', query: tagSlug.value ? { topic: tagSlug.value } : {} },
  { replace: true },
)
</script>

<template>
  <p class="py-16 text-center text-sm text-ink-muted">
    正在跳转到百科浏览…
  </p>
</template>
