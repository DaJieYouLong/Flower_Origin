<template>
  <div
    class="flex flex-wrap items-center gap-x-0.5 gap-y-1 border-t border-edge/50 pt-3"
    role="toolbar"
    aria-label="条目操作"
  >
    <button
      v-if="canUsePersonalization"
      type="button"
      class="entry-action-btn"
      :class="{ 'entry-action-btn-active': isFavorited }"
      :disabled="favoriteBusy"
      :aria-pressed="isFavorited ? 'true' : 'false'"
      @click="toggleFavorite"
    >
      {{ favoriteBusy ? '处理中…' : isFavorited ? '已收藏' : '收藏' }}
    </button>
    <NuxtLink
      v-else
      class="entry-action-btn"
      :to="loginRedirectHref"
    >
      收藏
    </NuxtLink>

    <span class="entry-action-sep" aria-hidden="true">·</span>

    <button
      v-if="canUsePersonalization"
      type="button"
      class="entry-action-btn"
      @click="emit('note')"
    >
      笔记
    </button>
    <NuxtLink
      v-else
      class="entry-action-btn"
      :to="loginRedirectHref"
    >
      笔记
    </NuxtLink>

    <span class="entry-action-sep" aria-hidden="true">·</span>

    <NuxtLink
      v-if="!user"
      class="entry-action-btn"
      :to="loginRedirectHref"
    >
      投稿
    </NuxtLink>
    <NuxtLink
      v-else
      class="entry-action-btn"
      :to="contributeHref"
      :prefetch="false"
    >
      投稿
    </NuxtLink>

    <template v-if="compareRecord">
      <span class="entry-action-sep" aria-hidden="true">·</span>
      <CatalogCompareToggleButton
        :record="compareRecord"
        compact
        class="entry-action-compare"
      />
    </template>

    <span class="entry-action-sep" aria-hidden="true">·</span>

    <button
      v-if="canReport"
      type="button"
      class="entry-action-btn entry-action-btn-muted"
      @click="emit('report')"
    >
      举报
    </button>
    <button
      v-else
      type="button"
      disabled
      class="entry-action-btn entry-action-btn-muted"
      title="暂不可举报"
    >
      举报
    </button>
  </div>
</template>

<script setup lang="ts">
import type { CatalogCardRecord } from '~/utils/articleCatalog'

const props = defineProps<{
  slug: string
  articleId?: string
  compareRecord?: CatalogCardRecord | null
}>()

const emit = defineEmits<{
  note: []
  report: []
}>()

const route = useRoute()
const user = useAuthUser()

const articleIdRef = computed(() => props.articleId)
const { isFavorited, favoriteBusy, toggleFavorite } = useArticleFavorite(articleIdRef)

const canUsePersonalization = computed(() => !!user.value && !!props.articleId)
const canReport = computed(() => !!props.articleId)

const loginRedirectHref = computed(() => {
  const path = encodeURIComponent(route.fullPath)
  return `/login?redirect=${path}`
})

const contributeHref = computed(() => `/p/${props.slug}/contribute`)
</script>
