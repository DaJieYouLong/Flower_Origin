<template>
  <div class="space-y-8">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-2xl font-semibold text-ink">条目管理</h1>
        <p class="mt-2 max-w-2xl text-sm text-ink-muted">
          左侧列表选择条目进行 PATCH 编辑；右侧表单可新建或更新。发布后可在前台
          <code class="rounded bg-primary-muted/25 px-1 text-xs">/p/{{ form.slug || '{slug}' }}</code>
          访问。
        </p>
      </div>
      <button
        type="button"
        class="rounded-lg border border-edge px-4 py-2 text-sm font-medium text-ink hover:border-primary hover:text-primary"
        @click="startCreate"
      >
        + 新建条目
      </button>
    </div>

    <div class="grid gap-8 xl:grid-cols-[minmax(240px,320px)_1fr]">
      <aside class="space-y-3">
        <p class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">
          条目列表（{{ listTotal }}）
        </p>
        <p v-if="listError" class="text-sm text-danger">{{ listError }}</p>
        <div v-if="listPending" class="text-sm text-ink-muted">加载列表…</div>
        <ul v-else class="max-h-[520px] space-y-2 overflow-y-auto pr-1">
          <li v-for="item in listItems" :key="item.id">
            <button
              type="button"
              class="w-full rounded-lg border px-3 py-2 text-left text-sm transition"
              :class="selectedId === item.id ? 'border-primary bg-primary-muted/30' : 'border-edge hover:border-primary/40'"
              @click="selectArticle(item.id)"
            >
              <span class="font-medium text-ink">{{ item.title_zh }}</span>
              <span class="mt-1 flex flex-wrap items-center gap-2 text-xs text-ink-muted">
                <code>{{ item.slug }}</code>
                <span>{{ ARTICLE_STATUS_LABELS[item.status] }}</span>
              </span>
            </button>
          </li>
        </ul>
      </aside>

      <form
        class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge"
        @submit.prevent="onSubmit"
      >
        <h2 class="text-lg font-semibold text-ink">
          {{ isEditing ? '编辑条目' : '新建条目' }}
        </h2>

        <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
          {{ errorMessage }}
        </p>
        <p v-if="successMessage" class="rounded-lg bg-primary-muted/40 px-3 py-2 text-sm text-ink" role="status">
          {{ successMessage }}
          <NuxtLink
            v-if="form.slug"
            class="ml-2 font-medium text-primary underline"
            :to="`/p/${form.slug}`"
            target="_blank"
          >
            查看前台
          </NuxtLink>
        </p>
        <p v-if="purgeMessage" class="rounded-lg bg-surface-base px-3 py-2 text-sm text-ink-muted" role="status">
          {{ purgeMessage }}
        </p>

        <div class="grid gap-4 sm:grid-cols-2">
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-slug">slug</label>
            <input
              id="article-slug"
              v-model.trim="form.slug"
              required
              maxlength="200"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-status">状态</label>
            <select
              id="article-status"
              v-model="form.status"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              <option value="draft">draft</option>
              <option value="pending_review">pending_review</option>
              <option value="published">published</option>
              <option value="rejected">rejected</option>
            </select>
          </div>
        </div>

        <div class="flex flex-col gap-1">
          <label class="text-xs font-semibold text-ink" for="article-title">中文标题</label>
          <input
            id="article-title"
            v-model.trim="form.title_zh"
            required
            maxlength="500"
            class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>

        <div class="grid gap-4 sm:grid-cols-2">
          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="article-summary">摘要</label>
            <input
              id="article-summary"
              v-model.trim="form.summary_zh"
              maxlength="1000"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-class">纲</label>
            <input
              id="article-class"
              v-model.trim="form.class_zh"
              maxlength="200"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-order">目</label>
            <input
              id="article-order"
              v-model.trim="form.order_zh"
              maxlength="200"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-family">科</label>
            <input
              id="article-family"
              v-model.trim="form.family_zh"
              maxlength="200"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="article-genus">属</label>
            <input
              id="article-genus"
              v-model.trim="form.genus_zh"
              maxlength="200"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1 sm:col-span-2">
            <label class="text-xs font-semibold text-ink" for="article-scientific">学名</label>
            <input
              id="article-scientific"
              v-model.trim="form.scientific_name"
              maxlength="500"
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
        </div>

        <div class="flex flex-col gap-1">
          <label class="text-xs font-semibold text-ink" for="article-body">正文（Markdown）</label>
          <textarea
            id="article-body"
            v-model="form.body_zh"
            rows="10"
            class="rounded-lg border border-edge bg-white/90 px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          />
        </div>

        <div class="flex flex-wrap gap-3 pt-2">
          <button
            type="submit"
            class="rounded-lg bg-primary px-5 py-2.5 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
            :disabled="submitting"
          >
            {{ submitting ? '保存中…' : isEditing ? '保存修改' : '创建条目' }}
          </button>
          <button
            v-if="isEditing && form.status === 'published'"
            type="button"
            class="rounded-lg border border-edge px-5 py-2.5 text-sm font-medium text-ink hover:border-primary hover:text-primary disabled:opacity-60"
            :disabled="purging"
            @click="onPurge"
          >
            {{ purging ? '请求中…' : '刷新前台缓存' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ARTICLE_STATUS_LABELS } from '~/constants/admin-articles-api'
import type { ArticleAdminDetail } from '~/types/api'
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ layout: 'admin', middleware: 'admin' })

const {
  listArticles,
  getArticle,
  createArticle,
  updateArticle,
  purgeArticleCache,
} = useAdminArticles()

const listItems = ref<Awaited<ReturnType<typeof listArticles>>['items']>([])
const listTotal = ref(0)
const listPending = ref(true)
const listError = ref('')

const selectedId = ref<string | null>(null)
const isEditing = computed(() => !!selectedId.value)

const form = reactive({
  slug: '',
  title_zh: '',
  body_zh: '',
  summary_zh: '',
  class_zh: '',
  order_zh: '',
  family_zh: '',
  genus_zh: '',
  scientific_name: '',
  status: 'published' as ArticleAdminDetail['status'],
})

const submitting = ref(false)
const purging = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const purgeMessage = ref('')

useSiteSeo({
  title: '条目管理',
  robots: 'noindex, nofollow',
})

function resetForm(status: ArticleAdminDetail['status'] = 'published') {
  form.slug = ''
  form.title_zh = ''
  form.body_zh = ''
  form.summary_zh = ''
  form.class_zh = ''
  form.order_zh = ''
  form.family_zh = ''
  form.genus_zh = ''
  form.scientific_name = ''
  form.status = status
}

function fillForm(article: ArticleAdminDetail) {
  form.slug = article.slug
  form.title_zh = article.title_zh
  form.body_zh = article.body_zh ?? ''
  form.summary_zh = article.summary_zh ?? ''
  form.class_zh = article.class_zh ?? ''
  form.order_zh = article.order_zh ?? ''
  form.family_zh = article.family_zh ?? ''
  form.genus_zh = article.genus_zh ?? ''
  form.scientific_name = article.scientific_name ?? ''
  form.status = article.status
}

async function loadList() {
  listPending.value = true
  listError.value = ''
  try {
    const res = await listArticles(1, 100)
    listItems.value = res.items
    listTotal.value = res.total
  }
  catch {
    listError.value = '加载条目列表失败'
  }
  finally {
    listPending.value = false
  }
}

function startCreate() {
  selectedId.value = null
  resetForm()
  errorMessage.value = ''
  successMessage.value = ''
  purgeMessage.value = ''
}

async function selectArticle(id: string) {
  selectedId.value = id
  errorMessage.value = ''
  successMessage.value = ''
  purgeMessage.value = ''
  try {
    const article = await getArticle(id)
    fillForm(article)
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '加载条目失败')
  }
}

function buildBody() {
  return {
    slug: form.slug,
    title_zh: form.title_zh,
    body_zh: form.body_zh || null,
    summary_zh: form.summary_zh || null,
    class_zh: form.class_zh || null,
    order_zh: form.order_zh || null,
    family_zh: form.family_zh || null,
    genus_zh: form.genus_zh || null,
    scientific_name: form.scientific_name || null,
    status: form.status,
  }
}

async function onSubmit() {
  errorMessage.value = ''
  successMessage.value = ''
  purgeMessage.value = ''
  submitting.value = true
  try {
    if (isEditing.value && selectedId.value) {
      const article = await updateArticle(selectedId.value, buildBody())
      successMessage.value = `已更新「${article.title_zh}」。`
      fillForm(article)
    }
    else {
      const article = await createArticle(buildBody())
      successMessage.value = `已创建「${article.title_zh}」。`
      selectedId.value = article.id
      fillForm(article)
    }
    await loadList()
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, isEditing.value ? '更新失败' : '创建失败')
  }
  finally {
    submitting.value = false
  }
}

async function onPurge() {
  if (!form.slug)
    return
  purging.value = true
  purgeMessage.value = ''
  errorMessage.value = ''
  try {
    const res = await purgeArticleCache({
      slug: form.slug,
      article_id: selectedId.value ?? undefined,
    })
    purgeMessage.value = res.status === 'not_implemented' || res.message === 'purge_not_configured'
      ? '开发环境：purge 未配置（需 PURGE_WEBHOOK_SECRET + NITRO_PURGE_SECRET）。'
      : res.status === 'ok'
        ? `已请求刷新前台缓存：/p/${form.slug}`
        : `缓存刷新失败：${res.message}`
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '刷新缓存失败')
  }
  finally {
    purging.value = false
  }
}

onMounted(loadList)
</script>
