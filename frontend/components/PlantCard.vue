<template>
  <!-- 横版卡片：用于百科浏览列表 -->
  <article v-if="variant === 'landscape'" class="ui-card group">
    <div class="flex flex-col sm:flex-row sm:items-stretch">
      <NuxtLink
        :to="`/p/${record.slug}`"
        class="flex min-w-0 flex-1 gap-4 p-4 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary sm:items-start sm:p-5"
      >
        <!-- 图片区域 -->
        <div class="relative h-28 w-28 shrink-0 overflow-hidden rounded-lg bg-surface-base ring-1 ring-edge/80 sm:h-32 sm:w-32">
          <div class="absolute inset-0" :style="{ backgroundImage: record.coverFallback }" aria-hidden="true" />
          <img
            v-if="record.cover_url && !imgBroken"
            :src="record.cover_url"
            alt=""
            width="128"
            height="128"
            loading="lazy"
            decoding="async"
            class="relative z-[1] h-full w-full object-cover object-center transition-transform duration-300 group-hover:scale-[1.02]"
            @error="imgBroken = true"
          >
        </div>

        <!-- 内容区域 -->
        <div class="min-w-0 flex-1 space-y-2.5">
          <div class="flex flex-wrap items-center gap-2">
            <h2 class="text-balance text-lg font-semibold leading-snug tracking-tight text-ink group-hover:text-primary transition-colors">
              {{ record.title_zh }}
            </h2>
            <CatalogSuitabilityBadge :tags="record.tags" />
          </div>

          <p v-if="record.scientific_name" class="text-xs leading-relaxed text-ink-muted">
            {{ record.scientific_name }}
          </p>

          <p class="line-clamp-3 text-sm leading-relaxed text-ink-muted">
            {{ record.summary_zh }}
          </p>

          <div v-if="record.tags.length" class="flex flex-wrap gap-1.5 pt-0.5">
            <span
              v-for="tag in record.tags"
              :key="tag.slug"
              class="ui-tag"
            >
              {{ tag.name_zh }}
            </span>
          </div>
        </div>
      </NuxtLink>
    </div>

    <div v-if="showCompare" class="ui-card-footer flex justify-end bg-surface-base/40">
      <CatalogCompareToggleButton :record="record" />
    </div>
  </article>

  <!-- 竖版卡片：用于图鉴/花历 -->
  <article v-else class="ui-card-interactive group flex flex-col">
    <NuxtLink
      :to="`/p/${record.slug}`"
      class="flex flex-col focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary"
    >
      <!-- 图片区域：grid 模式固定高度，避免 4:5 撑满视口 -->
      <div :class="imageContainerClass">
        <div class="absolute inset-0" :style="{ backgroundImage: record.coverFallback }" aria-hidden="true" />
        <img
          v-if="record.cover_url && !imgBroken"
          :src="record.cover_url"
          alt=""
          :width="portraitImageWidth"
          :height="portraitImageHeight"
          loading="lazy"
          decoding="async"
          class="relative z-[1] h-full w-full object-cover object-center transition-transform duration-300 group-hover:scale-[1.02]"
          @error="imgBroken = true"
        >
        <div v-if="showSuitabilityBadge && isPortrait" class="absolute left-2 top-2 z-[2]">
          <CatalogSuitabilityBadge :tags="record.tags" />
        </div>
        <div
          v-if="showCompare && isGridCard"
          class="absolute bottom-2 right-2 z-[2]"
        >
          <CatalogCompareToggleButton :record="record" compact />
        </div>
      </div>

      <div :class="isGridCard ? 'ui-card-body-compact' : 'ui-card-body'">
        <div>
          <h2
            class="text-balance font-semibold leading-snug tracking-tight text-ink group-hover:text-primary transition-colors"
            :class="isGridCard ? 'line-clamp-2 text-base' : 'text-lg'"
          >
            {{ record.title_zh }}
          </h2>
          <p
            v-if="record.scientific_name"
            class="mt-0.5 truncate text-xs text-ink-muted"
          >
            {{ record.scientific_name }}
          </p>
        </div>

        <!-- 图鉴：单行标签，替代多行 dl -->
        <div
          v-if="layout === 'full'"
          class="flex flex-wrap gap-1"
        >
          <template v-if="record.bloomSeasonTags.length">
            <span
              v-for="t in record.bloomSeasonTags.slice(0, 3)"
              :key="t"
              class="ui-tag"
            >
              {{ t }}
            </span>
          </template>
          <span v-else class="ui-tag text-ink-muted">{{ CATALOG_FIELD_MISSING }}</span>
          <span v-if="record.plantHabit" class="ui-tag">{{ record.plantHabit }}</span>
          <span
            v-for="color in record.flowerColors.slice(0, 2)"
            :key="color"
            class="ui-tag"
          >
            {{ color }}
          </span>
        </div>

        <p
          v-else
          class="text-sm leading-relaxed text-ink-muted"
          :class="isGridCard ? 'line-clamp-2' : 'line-clamp-3'"
        >
          {{ record.summary_zh }}
        </p>

        <div v-if="floriography" class="flex items-center gap-1.5">
          <span class="text-[10px] font-medium uppercase tracking-wider text-primary">花语</span>
          <span class="line-clamp-1 text-xs font-medium text-ink">{{ floriography }}</span>
        </div>
      </div>
    </NuxtLink>

    <div
      v-if="showCompare && !isGridCard"
      class="border-t border-edge/80 bg-surface-base/35 px-3 py-2"
    >
      <CatalogCompareToggleButton :record="record" />
    </div>
  </article>
</template>

<script setup lang="ts">
import { CATALOG_FIELD_MISSING } from '~/constants/curated-catalog'
import type { CatalogCardRecord } from '~/utils/articleCatalog'

type CardVariant = 'portrait' | 'landscape'
type CardLayout = 'compact' | 'full'
type ImageRatio = 'grid' | '4:5' | '5:3'

const props = withDefaults(
  defineProps<{
    record: CatalogCardRecord
    variant?: CardVariant
    layout?: CardLayout
    imageRatio?: ImageRatio
    showCompare?: boolean
    showSuitabilityBadge?: boolean
    floriography?: string | null
  }>(),
  {
    variant: 'portrait',
    layout: 'compact',
    imageRatio: '5:3',
    showCompare: false,
    showSuitabilityBadge: false,
    floriography: null,
  },
)

const imgBroken = ref(false)

watch(
  () => props.record.slug,
  () => {
    imgBroken.value = false
  },
)

const isPortrait = computed(() => props.variant === 'portrait')
const isGridCard = computed(() => props.imageRatio === 'grid')

const imageContainerClass = computed(() => {
  const baseClasses = 'relative w-full shrink-0 overflow-hidden bg-surface-base'
  if (props.imageRatio === 'grid')
    return `${baseClasses} h-28 sm:h-32`
  const aspectClass = props.imageRatio === '4:5' ? 'aspect-[4/5]' : 'aspect-[5/3]'
  return `${baseClasses} ${aspectClass}`
})

const portraitImageWidth = computed(() => {
  if (props.imageRatio === 'grid') return 320
  return props.imageRatio === '4:5' ? 480 : 640
})
const portraitImageHeight = computed(() => {
  if (props.imageRatio === 'grid') return 224
  return props.imageRatio === '4:5' ? 600 : 384
})
</script>
