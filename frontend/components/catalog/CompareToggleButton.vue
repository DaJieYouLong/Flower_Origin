<template>
  <button
    type="button"
    class="ui-btn-compare"
    :class="[
      selected ? 'ui-btn-compare-on' : 'ui-btn-compare-off',
      compact ? 'ui-btn-sm w-auto shrink-0 px-2.5' : '',
    ]"
    :aria-pressed="selected"
    :aria-label="selected ? `已加入对比：${record.title_zh}` : `加入对比：${record.title_zh}`"
    @click.stop.prevent="onClick"
  >
    <template v-if="compact">
      {{ selected ? '已选' : '对比' }}
    </template>
    <template v-else>
      {{ selected ? '已加入对比' : '加入对比' }}
    </template>
  </button>
</template>

<script setup lang="ts">
import type { CatalogCardRecord } from '~/utils/articleCatalog'

const props = defineProps<{
  record: CatalogCardRecord
  compact?: boolean
}>()

const { isSelected, toggle, replaceOldest, COMPARE_MAX } = useCompareSelection()
const replaceHint = ref(false)

const selected = computed(() => isSelected(props.record.slug))

function onClick() {
  replaceHint.value = false
  const result = toggle({
    slug: props.record.slug,
    title_zh: props.record.title_zh,
    cover_url: props.record.cover_url,
  })
  if (result === 'full')
    replaceHint.value = true
}

watch(
  () => replaceHint.value,
  (open) => {
    if (!open || !import.meta.client)
      return
    const ok = window.confirm(
      `对比栏已满（最多 ${COMPARE_MAX} 条）。是否替换最早加入的条目，改为「${props.record.title_zh}」？`,
    )
    if (ok) {
      replaceOldest({
        slug: props.record.slug,
        title_zh: props.record.title_zh,
        cover_url: props.record.cover_url,
      })
    }
    replaceHint.value = false
  },
)
</script>
