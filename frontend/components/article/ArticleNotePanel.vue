<script setup lang="ts">
import { NOTE_CONTENT_MAX_CHARS, type NotePublic } from '~/constants/personalization-api'

const props = defineProps<{
  open: boolean
  articleId: string
  articleTitle: string
}>()

const emit = defineEmits<{
  'update:open': [value: boolean]
  saved: []
}>()

const { getNoteByArticle, saveNoteByArticle, deleteNoteByArticle } = useNotes()

const draft = ref('')
const noteMeta = ref<NotePublic | null>(null)
const loadPending = ref(false)
const saving = ref(false)
const deleting = ref(false)
const deleteConfirmOpen = ref(false)
const loadError = ref(false)
const saveError = ref(false)

watch(() => props.open, async (isOpen) => {
  if (!isOpen)
    return
  await loadNote()
})

async function loadNote() {
  if (!props.articleId)
    return
  loadPending.value = true
  loadError.value = false
  saveError.value = false
  noteMeta.value = null
  draft.value = ''
  try {
    const note = await getNoteByArticle(props.articleId)
    noteMeta.value = note
    draft.value = note.content
  }
  catch (err: unknown) {
    const status = (err as { statusCode?: number })?.statusCode
    if (status === 404) {
      draft.value = ''
      return
    }
    loadError.value = true
  }
  finally {
    loadPending.value = false
  }
}

function close() {
  emit('update:open', false)
}

async function onSave() {
  if (!props.articleId || saving.value)
    return
  saving.value = true
  saveError.value = false
  try {
    const saved = await saveNoteByArticle(props.articleId, draft.value)
    noteMeta.value = saved
    emit('saved')
    close()
  }
  catch {
    saveError.value = true
  }
  finally {
    saving.value = false
  }
}

function requestDelete() {
  if (!props.articleId || !noteMeta.value || deleting.value)
    return
  deleteConfirmOpen.value = true
}

async function confirmDelete() {
  if (!props.articleId || !noteMeta.value || deleting.value)
    return
  deleting.value = true
  try {
    await deleteNoteByArticle(props.articleId)
    noteMeta.value = null
    draft.value = ''
    deleteConfirmOpen.value = false
    emit('saved')
    close()
  }
  finally {
    deleting.value = false
  }
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-4 sm:items-center"
      role="presentation"
      @click.self="close"
    >
      <div
        class="flex max-h-[min(90vh,40rem)] w-full max-w-lg flex-col rounded-2xl border border-edge bg-white shadow-lg"
        role="dialog"
        aria-modal="true"
        aria-labelledby="note-dialog-title"
      >
        <header class="flex items-start justify-between gap-3 border-b border-edge px-5 py-4">
          <div>
            <h2 id="note-dialog-title" class="text-lg font-semibold text-ink">
              私人笔记
            </h2>
            <p class="mt-1 text-sm text-ink-muted">
              {{ articleTitle }} · 仅自己可见
            </p>
          </div>
          <button
            type="button"
            class="rounded-lg px-2 py-1 text-sm text-ink-muted hover:bg-surface-elevated hover:text-ink"
            aria-label="关闭"
            @click="close"
          >
            ✕
          </button>
        </header>

        <div class="min-h-0 flex-1 overflow-y-auto px-5 py-4">
          <div
            v-if="loadPending"
            class="py-10 text-center text-sm text-ink-muted"
          >
            加载中…
          </div>
          <p
            v-else-if="loadError"
            class="text-sm text-danger"
          >
            笔记加载失败，请稍后重试。
          </p>
          <template v-else>
            <label class="sr-only" for="entry-note-content">笔记内容</label>
            <textarea
              id="entry-note-content"
              v-model="draft"
              rows="10"
              :maxlength="NOTE_CONTENT_MAX_CHARS"
              class="w-full rounded-lg border border-edge bg-surface-base px-4 py-3 text-sm leading-relaxed text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              placeholder="在此记录养护观察、花期或个人备忘…"
            />
            <p class="mt-2 text-xs text-ink-muted">
              {{ draft.length }} / {{ NOTE_CONTENT_MAX_CHARS }} 字
            </p>
            <p v-if="saveError" class="mt-2 text-sm text-danger">
              保存失败，请稍后重试。
            </p>
          </template>
        </div>

        <footer class="flex flex-wrap items-center justify-between gap-3 border-t border-edge px-5 py-4">
          <NuxtLink
            class="text-xs font-medium text-primary hover:underline"
            to="/me/notes"
            @click="close"
          >
            查看全部笔记
          </NuxtLink>
          <div class="flex flex-wrap gap-2">
            <button
              v-if="noteMeta"
              type="button"
              class="ui-btn-ghost ui-btn-sm"
              :disabled="deleting || saving"
              @click="requestDelete"
            >
              {{ deleting ? '删除中…' : '删除' }}
            </button>
            <button
              type="button"
              class="ui-btn-primary ui-btn-sm"
              :disabled="saving || loadPending || loadError"
              @click="onSave"
            >
              {{ saving ? '保存中…' : '保存' }}
            </button>
          </div>
        </footer>
      </div>
    </div>
  </Teleport>

  <UiConfirmDialog
    v-model:open="deleteConfirmOpen"
    title="删除笔记"
    :description="`确定删除「${articleTitle}」的私人笔记？此操作不可恢复。`"
    confirm-label="删除"
    variant="danger"
    :busy="deleting"
    @confirm="confirmDelete"
  />
</template>
