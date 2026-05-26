<template>
  <div class="space-y-8">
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
    >
      正在加载…
    </div>

    <div
      v-else-if="loadError"
      class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
    >
      无法加载笔记（条目可能未发布或不存在）。
      <NuxtLink class="mt-3 inline-block font-medium text-primary hover:underline" to="/me/notes">
        返回列表
      </NuxtLink>
    </div>

    <form
      v-else
      class="space-y-4 rounded-xl border border-edge bg-surface-elevated p-6"
      @submit.prevent="onSave"
    >
      <label class="block space-y-2">
        <span class="text-sm font-medium text-ink">笔记内容</span>
        <textarea
          v-model="draft"
          rows="12"
          maxlength="10000"
          class="w-full rounded-lg border border-edge bg-surface-base px-4 py-3 text-sm leading-relaxed text-ink focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          placeholder="记录养护观察、花期记录或个人备忘…"
        />
      </label>
      <p class="text-xs text-ink-muted">
        {{ draft.length }} / 10000 字
        <template v-if="noteMeta">
          · 创建于 {{ formatDate(noteMeta.created_at) }}
        </template>
      </p>
      <p v-if="saveError" class="text-sm text-red-700">
        保存失败，请稍后重试。
      </p>
      <div class="flex flex-wrap gap-3">
        <button
          type="submit"
          class="inline-flex min-h-[44px] items-center rounded-lg bg-primary px-5 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
          :disabled="saving"
        >
          {{ saving ? '保存中…' : '保存' }}
        </button>
        <button
          v-if="noteMeta"
          type="button"
          class="inline-flex min-h-[44px] items-center rounded-lg px-5 py-2 text-sm font-medium text-ink ring-1 ring-edge hover:text-primary disabled:opacity-60"
          :disabled="deleting"
          @click="onDelete"
        >
          {{ deleting ? '删除中…' : '删除笔记' }}
        </button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import type { NotePublic } from '~/constants/personalization-api'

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
const saveError = ref(false)

const articleSlug = computed(() => slugFromQuery.value || linkedArticle.value?.slug || null)
const articleTitle = computed(() => linkedArticle.value?.title_zh || null)

const { pending: loadPending, error: loadError } = await useAsyncData(
  () => `me-note-edit:${articleId.value}`,
  async () => {
    saveError.value = false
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
  try {
    const saved = await saveNoteByArticle(articleId.value, draft.value)
    noteMeta.value = saved
    await navigateTo('/me/notes')
  }
  catch {
    saveError.value = true
  }
  finally {
    saving.value = false
  }
}

async function onDelete() {
  if (!articleId.value || !noteMeta.value || deleting.value)
    return
  if (!import.meta.client || !window.confirm('确定删除这条笔记？'))
    return
  deleting.value = true
  try {
    await deleteNoteByArticle(articleId.value)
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
