<template>
  <div class="article-markdown" v-html="html" />
</template>

<script setup lang="ts">
import { renderMarkdown } from '~/utils/renderMarkdown'

const props = defineProps<{
  markdown: string
}>()

const html = computed(() => renderMarkdown(props.markdown))
</script>

<style scoped>
.article-markdown :deep(h1) {
  @apply text-2xl font-semibold tracking-tight text-ink;
}

.article-markdown :deep(h2:first-child),
.article-markdown :deep(h1:first-child) {
  @apply mt-0;
}

.article-markdown :deep(h2) {
  @apply mt-8 text-xl font-semibold text-ink;
}

.article-markdown :deep(h2:not(:first-child)) {
  @apply mt-10;
}

.article-markdown :deep(h3) {
  @apply mt-6 text-lg font-semibold text-ink;
}

.article-markdown :deep(p) {
  @apply mt-4 text-base leading-relaxed text-ink-muted;
}

.article-markdown :deep(ul),
.article-markdown :deep(ol) {
  @apply mt-4 space-y-2 pl-6 text-base leading-relaxed text-ink-muted;
}

.article-markdown :deep(ul) {
  @apply list-disc;
}

.article-markdown :deep(ol) {
  @apply list-decimal;
}

.article-markdown :deep(blockquote) {
  @apply mt-4 border-l-[3px] border-primary bg-primary-muted/10 px-4 py-3 text-sm leading-relaxed text-ink-muted;
}

.article-markdown :deep(a) {
  @apply font-medium text-primary underline-offset-4 hover:underline;
}

.article-markdown :deep(code) {
  @apply rounded bg-primary-muted/25 px-1.5 py-0.5 text-[0.9em] text-ink;
}

.article-markdown :deep(pre) {
  @apply mt-4 overflow-x-auto rounded-lg border border-edge bg-surface-base p-4 text-sm leading-relaxed text-ink;
}

.article-markdown :deep(pre code) {
  @apply bg-transparent p-0;
}

.article-markdown :deep(strong) {
  @apply font-semibold text-ink;
}

.article-markdown :deep(em) {
  @apply italic;
}

.article-markdown :deep(hr) {
  @apply my-8 border-edge;
}

.article-markdown :deep(table) {
  @apply mt-4 w-full border-collapse text-sm;
}

.article-markdown :deep(th),
.article-markdown :deep(td) {
  @apply border border-edge px-3 py-2 text-left;
}

.article-markdown :deep(th) {
  @apply bg-surface-base font-semibold text-ink;
}
</style>
