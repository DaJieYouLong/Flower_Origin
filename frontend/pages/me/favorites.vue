<template>
  <div class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-semibold text-ink">
        我的收藏
      </h1>
      <p class="text-sm leading-relaxed text-ink-muted">
        来自 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">GET /api/v1/me/favorites</code>，
        仅展示仍已发布的条目。
      </p>
    </header>

    <div
      v-if="pending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
    >
      正在加载收藏…
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
    >
      收藏列表加载失败，请稍后重试。
    </div>

    <template v-else-if="data">
      <p class="text-sm text-ink-muted">
        共 <strong class="font-medium text-ink">{{ data.total }}</strong> 条收藏
        <template v-if="data.total_pages > 1">
          · 第 {{ data.page }} / {{ data.total_pages }} 页
        </template>
      </p>

      <ul v-if="data.items.length" class="space-y-4">
        <li
          v-for="item in data.items"
          :key="item.article.id"
          class="flex flex-col gap-4 rounded-xl border border-edge bg-surface-elevated p-5 sm:flex-row sm:items-start sm:justify-between"
        >
          <div class="min-w-0 flex-1 space-y-2">
            <NuxtLink
              :to="`/p/${item.article.slug}`"
              class="text-lg font-semibold text-ink hover:text-primary"
            >
              {{ item.article.title_zh }}
            </NuxtLink>
            <p v-if="item.article.summary_zh" class="line-clamp-2 text-sm leading-relaxed text-ink-muted">
              {{ item.article.summary_zh }}
            </p>
            <p class="text-xs text-ink-muted">
              收藏于 {{ formatDate(item.favorited_at) }}
            </p>
          </div>
          <button
            type="button"
            class="inline-flex min-h-[44px] shrink-0 items-center justify-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge transition hover:bg-surface-base hover:text-primary disabled:opacity-60"
            :disabled="removingId === item.article.id"
            @click="onRemove(item.article.id)"
          >
            {{ removingId === item.article.id ? '取消中…' : '取消收藏' }}
          </button>
        </li>
      </ul>

      <p
        v-else
        class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      >
        还没有收藏条目。
        <NuxtLink class="mt-3 inline-block font-medium text-primary hover:underline" to="/browse">
          去百科浏览
        </NuxtLink>
      </p>

      <nav
        v-if="data.total_pages > 1"
        class="flex flex-wrap items-center justify-center gap-3"
        aria-label="收藏分页"
      >
        <NuxtLink
          v-if="data.page > 1"
          :to="{ query: { page: data.page - 1 } }"
          class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge hover:text-primary"
        >
          上一页
        </NuxtLink>
        <NuxtLink
          v-if="data.page < data.total_pages"
          :to="{ query: { page: data.page + 1 } }"
          class="inline-flex min-h-[44px] items-center rounded-lg px-4 py-2 text-sm font-medium text-ink ring-1 ring-edge hover:text-primary"
        >
          下一页
        </NuxtLink>
      </nav>
    </template>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

const route = useRoute()
const page = computed(() => {
  const raw = route.query.page
  const n = typeof raw === 'string' ? Number.parseInt(raw, 10) : 1
  return Number.isFinite(n) && n >= 1 ? n : 1
})

const { listFavorites, removeFavorite } = useFavorites()

const { data, pending, error, refresh } = await useAsyncData(
  () => `me-favorites:${page.value}`,
  () => listFavorites(page.value),
  { watch: [page] },
)

const removingId = ref<string | null>(null)

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

async function onRemove(articleId: string) {
  if (removingId.value)
    return
  removingId.value = articleId
  try {
    await removeFavorite(articleId)
    await refresh()
  }
  finally {
    removingId.value = null
  }
}

useSiteSeo({
  title: '我的收藏',
  robots: 'noindex, nofollow',
})
</script>
