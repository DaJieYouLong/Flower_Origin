<template>
  <div class="space-y-8">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-ink">
          首页编排
        </h1>
        <p class="mt-2 max-w-2xl text-sm text-ink-muted">
          维护首页全屏花艺章节：绑定<strong class="font-medium text-ink">已发布</strong>条目，可 override 叙事文案与专用封面。保存后尝试 purge 首页缓存。
        </p>
      </div>
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-lg border border-edge px-4 py-2 text-sm font-medium text-ink hover:border-primary"
          @click="addSlot"
        >
          + 添加槽位
        </button>
        <button
          type="button"
          class="rounded-lg border border-edge px-4 py-2 text-sm font-medium text-ink hover:border-primary"
          :disabled="previewBusy"
          @click="onPreview"
        >
          {{ previewBusy ? '预览中…' : '预览' }}
        </button>
        <button
          type="button"
          class="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
          :disabled="saveBusy"
          @click="onSave"
        >
          {{ saveBusy ? '保存中…' : '保存' }}
        </button>
      </div>
    </div>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>
    <p v-if="successMessage" class="rounded-lg bg-primary-muted/40 px-3 py-2 text-sm text-ink" role="status">
      {{ successMessage }}
    </p>

    <div class="grid gap-8 xl:grid-cols-[minmax(220px,280px)_1fr]">
      <aside class="space-y-2">
        <p class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">
          槽位顺序（{{ slots.length }}）
        </p>
        <ul class="space-y-2">
          <li v-for="(slot, index) in slots" :key="slot._key">
            <button
              type="button"
              class="w-full rounded-lg border px-3 py-2 text-left text-sm transition"
              :class="selectedIndex === index ? 'border-primary bg-primary-muted/30' : 'border-edge hover:border-primary/40'"
              @click="selectedIndex = index"
            >
              <span class="font-medium text-ink">
                {{ slot.display_name_zh?.trim() || articleLabel(slot.article_id) || `槽位 ${index + 1}` }}
              </span>
              <span class="mt-1 block text-xs text-ink-muted">
                {{ slot.is_enabled ? '展示' : '停用' }} · 序 {{ slot.sort_order }}
              </span>
            </button>
            <div class="mt-1 flex gap-1">
              <button type="button" class="rounded px-2 py-0.5 text-xs text-ink-muted ring-1 ring-edge hover:text-primary" :disabled="index === 0" @click="moveSlot(index, -1)">
                上移
              </button>
              <button type="button" class="rounded px-2 py-0.5 text-xs text-ink-muted ring-1 ring-edge hover:text-primary" :disabled="index === slots.length - 1" @click="moveSlot(index, 1)">
                下移
              </button>
              <button type="button" class="rounded px-2 py-0.5 text-xs text-danger ring-1 ring-edge hover:bg-danger/10" @click="removeSlot(index)">
                删除
              </button>
            </div>
          </li>
        </ul>
      </aside>

      <form
        v-if="currentSlot"
        class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge"
        @submit.prevent="onSave"
      >
        <h2 class="text-lg font-semibold text-ink">
          编辑槽位
        </h2>

        <div class="grid gap-4 sm:grid-cols-2">
          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-article">绑定条目（须已发布）</label>
            <select
              id="home-article"
              v-model="currentSlot.article_id"
              required
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              <option disabled value="">
                请选择条目
              </option>
              <option v-for="a in publishedArticles" :key="a.id" :value="a.id">
                {{ a.title_zh }}（{{ a.slug }}）
              </option>
            </select>
          </div>

          <label class="flex items-center gap-2 text-sm text-ink sm:col-span-2">
            <input v-model="currentSlot.is_enabled" type="checkbox" class="size-4 rounded border-edge">
            在首页展示
          </label>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-epigraph">扉页金句 epigraph_zh</label>
            <input id="home-epigraph" v-model="currentSlot.epigraph_zh" maxlength="32" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="home-display-name">展示名 display_name_zh</label>
            <input id="home-display-name" v-model="currentSlot.display_name_zh" maxlength="32" placeholder="留空则用条目标题" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="home-cta">按钮文案 cta_label_zh</label>
            <input id="home-cta" v-model="currentSlot.cta_label_zh" maxlength="16" placeholder="阅读条目" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-floriography">花语 floriography_zh</label>
            <input id="home-floriography" v-model="currentSlot.floriography_zh" maxlength="64" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-whisper">氛围低语 whisper_zh</label>
            <textarea id="home-whisper" v-model="currentSlot.whisper_zh" maxlength="140" rows="2" class="rounded-lg border border-edge bg-white/90 px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary" />
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-persona">拟人独白 persona_zh</label>
            <textarea id="home-persona" v-model="currentSlot.persona_zh" maxlength="320" rows="4" class="rounded-lg border border-edge bg-white/90 px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary" />
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-habit">习性一句 habit_whisper_zh</label>
            <input id="home-habit" v-model="currentSlot.habit_whisper_zh" maxlength="80" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-region">地域一句 region_whisper_zh</label>
            <input id="home-region" v-model="currentSlot.region_whisper_zh" maxlength="120" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="home-cover-key">首页封面 object_key</label>
            <div class="flex flex-wrap items-center gap-2">
              <input id="home-cover-key" v-model="currentSlot.cover_object_key" maxlength="512" placeholder="上传后自动填入" class="min-w-0 flex-1 h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
              <label class="inline-flex cursor-pointer items-center rounded-lg border border-edge px-3 py-2 text-sm font-medium text-ink hover:border-primary">
                上传封面
                <input type="file" accept="image/jpeg,image/png,image/webp" class="sr-only" @change="onCoverUpload">
              </label>
            </div>
            <p v-if="coverPreviewUrl" class="text-xs text-ink-muted">
              当前预览 URL：{{ coverPreviewUrl }}
            </p>
          </div>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="home-cover-alt">封面 alt cover_alt_zh</label>
            <input id="home-cover-alt" v-model="currentSlot.cover_alt_zh" maxlength="120" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="home-focal">构图焦点 cover_focal_point</label>
            <input id="home-focal" v-model="currentSlot.cover_focal_point" maxlength="32" placeholder="center / center top" class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary">
          </div>
        </div>
      </form>
    </div>

    <dialog
      ref="previewDialog"
      class="fixed inset-0 z-50 m-0 h-[100dvh] max-h-none w-full max-w-none border-0 bg-surface-base p-0 backdrop:bg-stone-900/40"
      @close="previewOpen = false"
    >
      <div class="sticky top-0 z-10 flex items-center justify-between border-b border-edge bg-surface-elevated/95 px-4 py-3 backdrop-blur">
        <p class="text-sm font-semibold text-ink">
          首页预览（未保存草稿）
        </p>
        <button type="button" class="rounded-lg border border-edge px-3 py-1.5 text-sm text-ink hover:border-primary" @click="closePreview">
          关闭
        </button>
      </div>
      <div v-if="previewChapters.length" class="flex flex-col">
        <HomeFlowerFullScreenChapter
          v-for="(chapter, i) in previewChapters"
          :key="`${chapter.slug}-${i}`"
          :item="chapter"
        />
      </div>
      <p v-else class="p-8 text-sm text-ink-muted">
        无启用槽位可预览。
      </p>
    </dialog>
  </div>
</template>

<script setup lang="ts">
import type { HomeFeaturedChapter, HomeFeaturedSlotUpsert } from '~/types/home-featured'
import { emptyHomeFeaturedSlot, mapHomeFeaturedPublic } from '~/types/home-featured'
import type { ArticleAdminListItem } from '~/composables/useAdminArticles'

definePageMeta({
  layout: 'admin',
  middleware: ['admin'],
})

type EditableSlot = HomeFeaturedSlotUpsert & { _key: string, id?: string }

const { fetchSlots, saveSlots, previewSlots, uploadHomeCover } = useAdminHomeFeatured()
const { listArticles } = useAdminArticles()

const slots = ref<EditableSlot[]>([])
const selectedIndex = ref(0)
const publishedArticles = ref<ArticleAdminListItem[]>([])
const errorMessage = ref('')
const successMessage = ref('')
const saveBusy = ref(false)
const previewBusy = ref(false)
const previewOpen = ref(false)
const previewChapters = ref<HomeFeaturedChapter[]>([])
const previewDialog = ref<HTMLDialogElement | null>(null)
const coverPreviewUrl = ref('')

const currentSlot = computed(() => slots.value[selectedIndex.value] ?? null)

function articleLabel(articleId: string) {
  const hit = publishedArticles.value.find(a => a.id === articleId)
  return hit?.title_zh ?? ''
}

function reindexSortOrders() {
  slots.value.forEach((slot, index) => {
    slot.sort_order = index
  })
}

function toUpsertPayload(list: EditableSlot[]): HomeFeaturedSlotUpsert[] {
  return list.map(({ _key, id, ...rest }) => ({
    ...rest,
    id: id ?? null,
  }))
}

function addSlot() {
  const slot: EditableSlot = {
    ...emptyHomeFeaturedSlot(slots.value.length),
    _key: crypto.randomUUID(),
  }
  slots.value.push(slot)
  selectedIndex.value = slots.value.length - 1
}

function removeSlot(index: number) {
  slots.value.splice(index, 1)
  reindexSortOrders()
  selectedIndex.value = Math.min(selectedIndex.value, Math.max(0, slots.value.length - 1))
}

function moveSlot(index: number, delta: number) {
  const target = index + delta
  if (target < 0 || target >= slots.value.length)
    return
  const copy = [...slots.value]
  const [row] = copy.splice(index, 1)
  copy.splice(target, 0, row)
  slots.value = copy
  reindexSortOrders()
  selectedIndex.value = target
}

async function loadPublishedArticles() {
  const all: ArticleAdminListItem[] = []
  let page = 1
  const pageSize = 100
  while (true) {
    const res = await listArticles(page, pageSize, 'published')
    all.push(...res.items)
    if (page >= res.total_pages || res.items.length === 0)
      break
    page += 1
  }
  return all
}

async function loadData() {
  errorMessage.value = ''
  try {
    const [slotRes, articles] = await Promise.all([
      fetchSlots(),
      loadPublishedArticles(),
    ])
    publishedArticles.value = articles
    slots.value = slotRes.items.map(row => ({
      _key: row.id,
      id: row.id,
      article_id: row.article_id,
      sort_order: row.sort_order,
      is_enabled: row.is_enabled,
      display_name_zh: row.display_name_zh,
      epigraph_zh: row.epigraph_zh,
      floriography_zh: row.floriography_zh,
      whisper_zh: row.whisper_zh,
      persona_zh: row.persona_zh,
      habit_whisper_zh: row.habit_whisper_zh,
      region_whisper_zh: row.region_whisper_zh,
      cta_label_zh: row.cta_label_zh,
      cover_object_key: row.cover_object_key,
      cover_alt_zh: row.cover_alt_zh,
      cover_fallback_css: row.cover_fallback_css,
      cover_focal_point: row.cover_focal_point,
    }))
    if (!slots.value.length)
      addSlot()
  }
  catch (err: unknown) {
    errorMessage.value = getApiErrorMessage(err, '加载首页编排失败')
    if (!slots.value.length)
      addSlot()
  }
}

async function onSave() {
  errorMessage.value = ''
  successMessage.value = ''
  saveBusy.value = true
  try {
    for (const slot of slots.value) {
      if (!slot.article_id) {
        errorMessage.value = '每个槽位必须绑定已发布条目'
        return
      }
    }
    const res = await saveSlots(toUpsertPayload(slots.value))
    slots.value = res.items.map(row => ({
      _key: row.id,
      id: row.id,
      article_id: row.article_id,
      sort_order: row.sort_order,
      is_enabled: row.is_enabled,
      display_name_zh: row.display_name_zh,
      epigraph_zh: row.epigraph_zh,
      floriography_zh: row.floriography_zh,
      whisper_zh: row.whisper_zh,
      persona_zh: row.persona_zh,
      habit_whisper_zh: row.habit_whisper_zh,
      region_whisper_zh: row.region_whisper_zh,
      cta_label_zh: row.cta_label_zh,
      cover_object_key: row.cover_object_key,
      cover_alt_zh: row.cover_alt_zh,
      cover_fallback_css: row.cover_fallback_css,
      cover_focal_point: row.cover_focal_point,
    }))
    successMessage.value = '已保存首页编排'
  }
  catch (err: unknown) {
    errorMessage.value = getApiErrorMessage(err, '保存失败')
  }
  finally {
    saveBusy.value = false
  }
}

async function onPreview() {
  errorMessage.value = ''
  previewBusy.value = true
  try {
    const res = await previewSlots(toUpsertPayload(slots.value))
    previewChapters.value = res.items.map(mapHomeFeaturedPublic)
    previewOpen.value = true
    previewDialog.value?.showModal()
  }
  catch (err: unknown) {
    errorMessage.value = getApiErrorMessage(err, '预览失败')
  }
  finally {
    previewBusy.value = false
  }
}

function closePreview() {
  previewDialog.value?.close()
}

async function onCoverUpload(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0]
  if (!file || !currentSlot.value)
    return
  errorMessage.value = ''
  try {
    const res = await uploadHomeCover(file)
    currentSlot.value.cover_object_key = res.object_key
    coverPreviewUrl.value = res.public_url
  }
  catch (err: unknown) {
    errorMessage.value = getApiErrorMessage(err, '封面上传失败')
  }
  finally {
    input.value = ''
  }
}

watch(selectedIndex, () => {
  coverPreviewUrl.value = ''
})

await loadData()
</script>
