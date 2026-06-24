<script setup lang="ts">
import type { ArticleImage } from '~/types/api'

const props = defineProps<{
  images: ArticleImage[]
  title?: string
}>()

const activeIndex = ref(0)
const mainBroken = ref(false)

const sortedImages = computed(() =>
  [...props.images].sort((a, b) => {
    if (a.is_cover !== b.is_cover)
      return a.is_cover ? -1 : 1
    return a.sort_order - b.sort_order
  }),
)

const activeImage = computed(() => sortedImages.value[activeIndex.value] ?? null)

watch(
  () => props.images,
  () => {
    activeIndex.value = 0
    mainBroken.value = false
  },
  { deep: true },
)

function selectImage(index: number) {
  if (index < 0 || index >= sortedImages.value.length)
    return
  activeIndex.value = index
  mainBroken.value = false
}

function onKeydown(event: KeyboardEvent) {
  if (event.key === 'ArrowLeft')
    selectImage(activeIndex.value - 1)
  else if (event.key === 'ArrowRight')
    selectImage(activeIndex.value + 1)
}

function imageAlt(image: ArticleImage) {
  return image.caption || `${props.title ?? '条目'} 图鉴图`
}
</script>

<template>
  <div
    class="space-y-4"
    tabindex="0"
    role="region"
    aria-label="图鉴影像画廊"
    @keydown="onKeydown"
  >
    <figure class="w-full overflow-hidden rounded-xl bg-surface-base ring-1 ring-edge">
      <div class="relative flex min-h-[12rem] max-h-[min(52vh,480px)] w-full items-center justify-center bg-surface-elevated">
        <img
          v-if="activeImage?.public_url && !mainBroken"
          :key="activeImage.id"
          :src="activeImage.public_url"
          :alt="imageAlt(activeImage)"
          width="960"
          height="720"
          decoding="async"
          class="max-h-[min(52vh,480px)] max-w-full object-contain object-center"
          @error="mainBroken = true"
        >
        <div
          v-else
          class="flex h-full min-h-[220px] items-center justify-center px-6 text-center text-sm text-ink-muted"
        >
          {{ mainBroken ? '主图加载失败，请尝试选择其他缩略图。' : '图片 URL 不可用' }}
        </div>
      </div>
      <figcaption class="border-t border-edge px-4 py-3 text-xs text-ink-muted">
        <span
          v-if="activeImage?.is_cover"
          class="mr-2 rounded bg-primary-muted/50 px-2 py-0.5 font-medium text-primary"
        >
          封面
        </span>
        {{ activeImage?.caption || '暂无图注' }}
        <span v-if="activeImage?.license" class="ml-2 text-ink-muted/80">· {{ activeImage.license }}</span>
        <span v-if="sortedImages.length > 1" class="ml-2 text-ink-muted/70">
          · {{ activeIndex + 1 }} / {{ sortedImages.length }}
        </span>
      </figcaption>
    </figure>

    <div
      v-if="sortedImages.length > 1"
      class="flex flex-wrap gap-2"
      role="tablist"
      aria-label="图鉴缩略图"
    >
      <button
        v-for="(image, index) in sortedImages"
        :key="image.id"
        type="button"
        role="tab"
        :aria-selected="index === activeIndex ? 'true' : 'false'"
        :aria-label="imageAlt(image)"
        class="relative h-16 w-20 shrink-0 overflow-hidden rounded-lg ring-1 transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
        :class="index === activeIndex ? 'ring-primary ring-2' : 'ring-edge hover:ring-primary/50'"
        @click="selectImage(index)"
      >
        <img
          v-if="image.public_url"
          :src="image.public_url"
          alt=""
          width="80"
          height="64"
          loading="lazy"
          decoding="async"
          class="h-full w-full object-cover object-center"
        >
        <span
          v-if="image.is_cover"
          class="absolute left-0 top-0 rounded-br bg-primary/90 px-1 text-[10px] font-medium text-white"
        >
          封
        </span>
      </button>
    </div>
  </div>
</template>
