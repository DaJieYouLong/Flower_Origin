<template>
  <span
    v-if="result"
    class="inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-semibold leading-none"
    :class="badgeClass"
    :title="`本地适生：${result.label}`"
  >
    {{ result.label }}
  </span>
</template>

<script setup lang="ts">
import type { ArticleCare } from '~/constants/article-care'
import type { TagSummary } from '~/constants/browse-api'
import { assessSuitability } from '~/utils/suitability'

const props = defineProps<{
  tags?: TagSummary[]
  care?: ArticleCare | null
}>()

const { province } = useUserRegion()

const result = computed(() =>
  assessSuitability({
    province: province.value,
    tags: props.tags,
    care: props.care,
  }),
)

const badgeClass = computed(() => {
  if (!result.value)
    return ''
  switch (result.value.level) {
    case 'good':
      return 'bg-primary-muted/70 text-ink ring-1 ring-primary/25'
    case 'caution':
      return 'bg-accent-warm/25 text-ink ring-1 ring-accent-warm/40'
    default:
      return 'bg-edge/40 text-ink-muted ring-1 ring-edge'
  }
})
</script>
