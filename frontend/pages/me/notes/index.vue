<template>
  <div class="catalog-page space-y-6">
    <CatalogPageHeading
      title="我的笔记"
      subtitle="在条目页点击「笔记」可弹窗记录；此处查看全部已保存的私人笔记。"
    />

    <div
      v-if="pending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      role="status"
    >
      正在加载笔记…
    </div>

    <CatalogEmptyState
      v-else-if="error"
      title="笔记列表加载失败"
      description="请稍后重试"
    />

    <template v-else-if="data">
      <CatalogResultsBar
        :total="data.total"
        :page="data.page"
        :total-pages="data.total_pages || 1"
      />

      <ul v-if="data.items.length" class="grid gap-3">
        <li
          v-for="item in data.items"
          :key="item.article_id"
          class="ui-card"
        >
          <div class="ui-card-body">
            <div class="flex flex-wrap items-baseline justify-between gap-2">
              <NuxtLink
                :to="`/p/${item.slug}`"
                class="text-lg font-semibold text-ink hover:text-primary"
              >
                {{ item.title_zh }}
              </NuxtLink>
              <div class="flex items-center gap-3 text-xs font-medium">
                <NuxtLink
                  :to="noteEditHref(item)"
                  class="text-primary hover:underline"
                >
                  编辑
                </NuxtLink>
                <button
                  type="button"
                  class="text-danger hover:underline disabled:opacity-60"
                  :disabled="deletingId === item.article_id"
                  @click="onDelete(item)"
                >
                  {{ deletingId === item.article_id ? '删除中…' : '删除' }}
                </button>
              </div>
            </div>
            <p class="line-clamp-3 whitespace-pre-wrap text-sm leading-relaxed text-ink-muted">
              {{ item.content || '（空笔记）' }}
            </p>
            <p class="text-xs text-ink-muted">
              更新于 {{ formatDate(item.updated_at) }}
            </p>
          </div>
        </li>
      </ul>

      <CatalogEmptyState
        v-else
        title="还没有笔记"
        description="打开任意已发布条目，点击「笔记」即可记录个人观察与备忘。"
      >
        <template #actions>
          <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/browse">
            去百科浏览
          </NuxtLink>
        </template>
      </CatalogEmptyState>

      <CatalogPagination
        v-if="data.total_pages > 1"
        :page="data.page"
        :total-pages="data.total_pages"
        :prev-to="{ query: { page: data.page - 1 } }"
        :next-to="{ query: { page: data.page + 1 } }"
      />
    </template>

    <UiConfirmDialog
      v-model:open="deleteConfirmOpen"
      title="删除笔记"
      :description="deleteConfirmDescription"
      confirm-label="删除"
      variant="danger"
      :busy="!!deletingId"
      @confirm="confirmDelete"
    />
  </div>
</template>

<script setup lang="ts">
import type { NoteListItem } from '~/constants/personalization-api'

definePageMeta({ layout: 'me', middleware: 'auth' })

const route = useRoute()
const page = computed(() => {
  const raw = route.query.page
  const n = typeof raw === 'string' ? Number.parseInt(raw, 10) : 1
  return Number.isFinite(n) && n >= 1 ? n : 1
})

const { listNotes, deleteNoteByArticle } = useNotes()

const deletingId = ref<string | null>(null)
const deleteConfirmOpen = ref(false)
const pendingDelete = ref<NoteListItem | null>(null)

const deleteConfirmDescription = computed(() => {
  const title = pendingDelete.value?.title_zh?.trim()
  return title
    ? `确定删除「${title}」的私人笔记？此操作不可恢复。`
    : '确定删除这条私人笔记？此操作不可恢复。'
})

const { data, pending, error, refresh } = await useAsyncData(
  () => `me-notes:${page.value}`,
  () => listNotes(page.value),
  { watch: [page] },
)

function noteEditHref(item: NoteListItem) {
  const q = new URLSearchParams({ slug: item.slug })
  return `/me/notes/${item.article_id}?${q.toString()}`
}

function onDelete(item: NoteListItem) {
  if (deletingId.value)
    return
  pendingDelete.value = item
  deleteConfirmOpen.value = true
}

async function confirmDelete() {
  const item = pendingDelete.value
  if (!item || deletingId.value)
    return
  deletingId.value = item.article_id
  try {
    await deleteNoteByArticle(item.article_id)
    deleteConfirmOpen.value = false
    pendingDelete.value = null
    await refresh()
  }
  finally {
    deletingId.value = null
  }
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

useSiteSeo({
  title: '我的笔记',
  robots: 'noindex, nofollow',
})
</script>
