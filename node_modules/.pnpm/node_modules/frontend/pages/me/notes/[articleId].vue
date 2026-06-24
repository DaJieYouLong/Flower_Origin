<template>
  <div class="catalog-page mx-auto max-w-2xl space-y-6">
    <header class="space-y-3">
      <NuxtLink
        to="/me/notes"
        class="inline-flex text-sm font-medium text-primary hover:underline"
      >
        ← 返回笔记列表
      </NuxtLink>
      <h1 class="text-2xl font-semibold text-ink sm:text-3xl">
        编辑笔记
      </h1>
      <p v-if="articleSlug" class="text-sm text-ink-muted">
        关联条目：
        <NuxtLink :to="`/p/${articleSlug}`" class="font-medium text-primary hover:underline">
          {{ articleTitle || articleSlug }}
        </NuxtLink>
      </p>
    </header>

    <div
      v-if="loadPending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      role="status"
    >
      正在加载…
    </div>

    <CatalogEmptyState
      v-else-if="loadError"
      title="无法加载笔记"
      description="条目可能未发布或不存在。"
    >
      <template #actions>
        <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/me/notes">
          返回列表
        </NuxtLink>
      </template>
    </CatalogEmptyState>

    <form
      v-else
      class="catalog-filter-panel space-y-4"
      @submit.prevent="onSave"
    >
      <label class="block space-y-2">
        <span class="catalog-section-label">笔记内容</span>
        <textarea
          v-model="draft"
          rows="14"
          :maxlength="NOTE_CONTENT_MAX_CHARS"
          class="w-full rounded-lg border border-edge bg-surface-base px-4 py-3 text-sm leading-relaxed text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          placeholder="记录养护观察、花期记录或个人备忘…"
        />
      </label>
      <p class="text-xs text-ink-muted">
        {{ draft.length }} / {{ NOTE_CONTENT_MAX_CHARS }} 字
        <template v-if="noteMeta">
          · 更新于 {{ formatDate(noteMeta.updated_at) }}
        </template>
      </p>
      <p v-if="saveError" class="text-sm text-danger" role="alert">
        保存失败，请稍后重试。
      </p>
      <p v-if="saveSuccess" class="text-sm text-primary" role="status">
        已保存。
      </p>
      <div class="flex flex-wrap gap-3 border-t border-edge/80 pt-4">
        <button
          type="submit"
          class="ui-btn-primary min-h-11"
          :disabled="saving"
        >
          {{ saving ? '保存中…' : '保存' }}
        </button>
        <NuxtLink
          v-if="articleSlug"
          class="ui-btn-secondary min-h-11"
          :to="`/p/${articleSlug}`"
        >
          查看条目
        </NuxtLink>
        <button
          v-if="noteMeta"
          type="button"
          class="ui-btn-ghost min-h-11"
          :disabled="deleting"
          @click="onDelete"
        >
          {{ deleting ? '删除中…' : '删除笔记' }}
        </button>
      </div>
    </form>

    <UiConfirmDialog
      v-model:open="deleteConfirmOpen"
      title="删除笔记"
      :description="deleteConfirmDescription"
      confirm-label="删除"
      variant="danger"
      :busy="deleting"
      @confirm="confirmDelete"
    />
  </div>
</template>

<script setup lang="ts">
import { NOTE_CONTENT_MAX_CHARS, type NotePublic } from '~/constants/personalization-api'

definePageMeta({ layout: 'me', middleware: 'auth' })

const route = useRoute()

const articleId = computed(() => {
  const raw = route.params.articleId
  return typeof raw === 'string' ? raw : ''
})

const slugFromQuery = computed(() => {
  const raw = route.query.slug
  return typeof raw === 'string' && raw.trim() ? raw.trim() : ''
})

const { data: linkedArticle } = await useArticleDetail(slugFromQuery)

const { getNoteByArticle, saveNoteByArticle, deleteNoteByArticle } = useNotes()

const draft = ref('')
const noteMeta = ref<NotePublic | null>(null)
const saving = ref(false)
const deleting = ref(false)
const deleteConfirmOpen = ref(false)
const saveError = ref(false)
const saveSuccess = ref(false)

const articleSlug = computed(() => slugFromQuery.value || linkedArticle.value?.slug || null)
const articleTitle = computed(() => linkedArticle.value?.title_zh || null)

const deleteConfirmDescription = computed(() => {
  const title = articleTitle.value?.trim()
  return title
    ? `确定删除「${title}」的私人笔记？此操作不可恢复。`
    : '确定删除这条私人笔记？此操作不可恢复。'
})

const { pending: loadPending, error: loadError } = await useAsyncData(
  () => `me-note-edit:${articleId.value}`,
  async () => {
    saveError.value = false
    saveSuccess.value = false
    noteMeta.value = null
    draft.value = ''

    if (!articleId.value)
      throw new Error('missing article id')

    try {
      const note = await getNoteByArticle(articleId.value)
      noteMeta.value = note
      draft.value = note.content
    }
    catch (err: unknown) {
      const status = (err as { statusCode?: number })?.statusCode
      if (status !== 404)
        throw err
      draft.value = ''
    }

    return true
  },
  { watch: [articleId] },
)

async function onSave() {
  if (!articleId.value || saving.value)
    return
  saving.value = true
  saveError.value = false
  saveSuccess.value = false
  try {
    const saved = await saveNoteByArticle(articleId.value, draft.value)
    noteMeta.value = saved
    saveSuccess.value = true
  }
  catch {
    saveError.value = true
  }
  finally {
    saving.value = false
  }
}

function onDelete() {
  if (!articleId.value || !noteMeta.value || deleting.value)
    return
  deleteConfirmOpen.value = true
}

async function confirmDelete() {
  if (!articleId.value || !noteMeta.value || deleting.value)
    return
  deleting.value = true
  try {
    await deleteNoteByArticle(articleId.value)
    deleteConfirmOpen.value = false
    await navigateTo('/me/notes')
  }
  finally {
    deleting.value = false
  }
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

useSiteSeo({
  title: '编辑笔记',
  robots: 'noindex, nofollow',
})
</script>
