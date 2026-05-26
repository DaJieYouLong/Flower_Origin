<script setup lang="ts">
import type { ArticleImage } from '~/types/api'

defineProps<{
  images: ArticleImage[]
  title?: string
}>()
</script>

<template>
  <div class="space-y-6">
    <div
      v-for="image in images"
      :key="image.id"
      class="overflow-hidden rounded-xl bg-surface-base ring-1 ring-edge"
    >
      <figure>
        <div class="relative aspect-[4/3] w-full max-w-2xl bg-surface-elevated">
          <img
            v-if="image.public_url"
            :src="image.public_url"
            :alt="image.caption || `${title ?? '条目'} 图鉴图`"
            width="960"
            height="720"
            loading="lazy"
            decoding="async"
            class="h-full w-full object-cover object-center"
          >
          <div
            v-else
            class="flex h-full min-h-[180px] items-center justify-center px-6 text-center text-sm text-ink-muted"
          >
            图片 URL 不可用
          </div>
        </div>
        <figcaption class="border-t border-edge px-4 py-3 text-xs text-ink-muted">
          <span v-if="image.is_cover" class="mr-2 rounded bg-primary-muted/50 px-2 py-0.5 font-medium text-primary">
            封面
          </span>
          {{ image.caption || '暂无图注' }}
          <span v-if="image.license" class="ml-2 text-ink-muted/80">· {{ image.license }}</span>
        </figcaption>
      </figure>
    </div>
  </div>
</template>
