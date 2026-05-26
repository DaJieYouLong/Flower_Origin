<template>
  <div class="space-y-8">
    <header class="space-y-2">
      <h1 class="text-3xl font-semibold text-ink">
        我的笔记
      </h1>
      <p class="text-sm leading-relaxed text-ink-muted">
        每条已发布条目最多一条私人笔记，可在条目页或下方列表进入编辑。
      </p>
    </header>

    <div
      v-if="pending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
    >
      正在加载笔记…
    </div>

    <div
      v-else-if="error"
      class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
    >
      笔记列表加载失败，请稍后重试。
    </div>

    <template v-else-if="data">
      <p class="text-sm text-ink-muted">
        共 <strong class="font-medium text-ink">{{ data.total }}</strong> 条笔记
        <template v-if="data.total_pages > 1">
          · 第 {{ data.page }} / {{ data.total_pages }} 页
        </template>
      </p>

      <ul v-if="data.items.length" class="space-y-4">
        <li
          v-for="item in data.items"
          :key="item.article_id"
          class="rounded-xl border border-edge bg-surface-elevated p-5"
        >
          <div class="flex flex-wrap items-baseline justify-between gap-2">
            <NuxtLink
              :to="`/p/${item.slug}`"
              class="text-lg font-semibold text-ink hover:text-primary"
            >
              {{ item.title_zh }}
            </NuxtLink>
            <NuxtLink
              :to="`/me/notes/${item.article_id}`"
              class="text-sm font-medium text-primary hover:underline"
            >
              编辑
            </NuxtLink>
          </div>
          <p class="mt-3 line-clamp-3 whitespace-pre-wrap text-sm leading-relaxed text-ink-muted">
            {{ item.content || '（空笔记）' }}
          </p>
          <p class="mt-2 text-xs text-ink-muted">
            更新于 {{ formatDate(item.updated_at) }}
          </p>
        </li>
      </ul>

      <p
        v-else
        class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      >
        还没有笔记。打开任意已发布条目，点击「笔记」即可创建。
        <NuxtLink class="mt-3 inline-block font-medium text-primary hover:underline" to="/browse">
          去百科浏览
        </NuxtLink>
      </p>

      <nav
        v-if="data.total_pages > 1"
        class="flex flex-wrap items-center justify-center gap-3"
        aria-label="笔记分页"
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

const { listNotes } = useNotes()

const { data, pending, error } = await useAsyncData(
  () => `me-notes:${page.value}`,
  () => listNotes(page.value),
  { watch: [page] },
)

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

useSiteSeo({
  title: '我的笔记',
  robots: 'noindex, nofollow',
})
</script>
