<template>
  <div
    v-if="hasContent"
    class="grid gap-3 sm:grid-cols-2 lg:grid-cols-3"
    aria-label="条目要点"
  >
    <div
      v-if="identityBlock"
      class="rounded-xl border border-edge bg-surface-base/60 p-4"
    >
      <h3 class="text-xs font-semibold uppercase tracking-[0.14em] text-primary-muted">
        识别与花期
      </h3>
      <dl class="mt-3 space-y-2 text-sm">
        <div v-if="plantHabit">
          <dt class="text-ink-muted">株型</dt>
          <dd class="mt-0.5 font-medium text-ink">{{ plantHabit }}</dd>
        </div>
        <div v-if="bloomLine">
          <dt class="text-ink-muted">花期</dt>
          <dd class="mt-0.5 font-medium text-ink">{{ bloomLine }}</dd>
        </div>
        <div v-if="flowerColors.length">
          <dt class="text-ink-muted">花色</dt>
          <dd class="mt-1.5 flex flex-wrap gap-1">
            <span v-for="c in flowerColors" :key="c" class="ui-tag">{{ c }}</span>
          </dd>
        </div>
      </dl>
    </div>

    <div
      v-if="morphologyExtras.length"
      class="rounded-xl border border-edge bg-surface-base/60 p-4"
    >
      <h3 class="text-xs font-semibold uppercase tracking-[0.14em] text-primary-muted">
        形态特征
      </h3>
      <dl class="mt-3 space-y-2 text-sm">
        <div v-for="item in morphologyExtras" :key="item.label">
          <dt class="text-ink-muted">{{ item.label }}</dt>
          <dd class="mt-0.5 text-ink">{{ item.text }}</dd>
        </div>
      </dl>
    </div>

    <div
      v-if="showCarePreview && careHighlights.length"
      class="rounded-xl border border-edge bg-surface-base/60 p-4"
    >
      <h3 class="text-xs font-semibold uppercase tracking-[0.14em] text-primary-muted">
        养护概要
      </h3>
      <dl class="mt-3 space-y-2 text-sm">
        <div v-for="item in careHighlights" :key="item.label">
          <dt class="text-ink-muted">{{ item.label }}</dt>
          <dd class="mt-0.5 leading-relaxed text-ink">{{ item.text }}</dd>
        </div>
      </dl>
      <NuxtLink
        :to="{ path: `/p/${article.slug}`, query: { tab: 'care' } }"
        replace
        class="mt-3 inline-flex text-xs font-medium text-primary hover:underline"
      >
        查看完整养护 →
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ArticleDetail } from '~/types/api'
import { CATALOG_FIELD_MISSING } from '~/constants/curated-catalog'
import { careHasApiContent } from '~/utils/articleCare'

const props = withDefaults(
  defineProps<{
    article: ArticleDetail
    showCarePreview?: boolean
  }>(),
  { showCarePreview: true },
)

const plantHabit = computed(() => {
  const v = props.article.morphology?.plant_habit?.trim()
  return v && v !== CATALOG_FIELD_MISSING && v !== '不确定' ? v : null
})

const flowerColors = computed(() =>
  (props.article.morphology?.flower_colors ?? []).filter(Boolean),
)

const bloomLine = computed(() => {
  const p = props.article.phenology
  if (!p)
    return null
  const parts: string[] = []
  if (p.bloom_month_start && p.bloom_month_end) {
    parts.push(
      p.bloom_month_start === p.bloom_month_end
        ? `${p.bloom_month_start} 月`
        : `${p.bloom_month_start}–${p.bloom_month_end} 月`,
    )
  }
  const tags = (p.bloom_season_tags ?? []).filter(Boolean)
  if (tags.length)
    parts.push(tags.join('、'))
  return parts.length ? parts.join(' · ') : null
})

const identityBlock = computed(() =>
  Boolean(plantHabit.value || bloomLine.value || flowerColors.value.length),
)

const careHighlights = computed(() => {
  const c = props.article.care
  if (!careHasApiContent(c))
    return []
  const rows: { label: string, text: string }[] = []
  if (c?.light?.trim())
    rows.push({ label: '光照', text: c.light.trim() })
  if (c?.watering?.trim())
    rows.push({ label: '浇水', text: c.watering.trim() })
  if (c?.soil?.trim())
    rows.push({ label: '基质', text: c.soil.trim() })
  return rows.slice(0, 3)
})

const morphologyExtras = computed(() => {
  const m = props.article.morphology
  if (!m)
    return []
  const rows: { label: string, text: string }[] = []
  const add = (label: string, value: string | null | undefined) => {
    const t = value?.trim()
    if (t && t !== '不确定' && t !== CATALOG_FIELD_MISSING)
      rows.push({ label, text: t })
  }
  add('叶序', m.leaf_phylotaxy)
  add('叶形', m.leaf_shape_simple)
  add('花序', m.inflorescence_type)
  add('花对称', m.flower_symmetry)
  return rows.slice(0, 4)
})

const hasContent = computed(() =>
  identityBlock.value
  || morphologyExtras.value.length > 0
  || (props.showCarePreview && careHighlights.value.length > 0),
)
</script>
