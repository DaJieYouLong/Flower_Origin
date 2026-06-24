<template>
  <div class="catalog-page mx-auto max-w-2xl">
    <header class="space-y-3">
      <NuxtLink
        class="inline-flex text-sm font-medium text-primary hover:underline"
        :to="`/p/${slug}`"
      >
        ← 返回条目
      </NuxtLink>
      <p class="catalog-section-label">
        改进条目
      </p>
      <h1 class="text-2xl font-semibold text-ink sm:text-3xl">
        投稿修订 · {{ articleTitle }}
      </h1>
      <p class="text-sm leading-relaxed text-ink-muted">
        提交后将进入待审核队列；通过后内容会合并到条目
        <NuxtLink class="text-primary underline" :to="`/p/${slug}`">{{ slug }}</NuxtLink>。
        可在
        <NuxtLink class="text-primary underline" to="/me/contributions">我的贡献</NuxtLink>
        查看进度。
      </p>
    </header>

    <div
      v-if="user && !user.email_verified"
      class="rounded-xl border border-edge bg-surface-elevated px-4 py-3 text-sm text-ink-muted"
      role="status"
    >
      投稿前须完成邮箱验证。请查收验证邮件，或在
      <NuxtLink class="font-medium text-primary underline" to="/me/account">帐户与安全</NuxtLink>
      重新发送验证链接。
    </div>

    <form
      v-if="articleReady && user?.email_verified"
      class="catalog-filter-panel space-y-5"
      @submit.prevent="onSubmit"
    >
      <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
        {{ errorMessage }}
      </p>
      <p v-if="successMessage" class="rounded-lg bg-primary-muted/40 px-3 py-2 text-sm text-ink" role="status">
        {{ successMessage }}
      </p>

      <div class="grid gap-4 sm:grid-cols-2">
        <div class="flex flex-col gap-1 sm:col-span-2">
          <label class="catalog-section-label" for="contrib-title">建议标题</label>
          <input
            id="contrib-title"
            v-model.trim="form.title_zh"
            maxlength="500"
            class="h-10 rounded-lg border border-edge bg-surface-base px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>
        <div class="flex flex-col gap-1 sm:col-span-2">
          <label class="catalog-section-label" for="contrib-summary">建议摘要</label>
          <input
            id="contrib-summary"
            v-model.trim="form.summary_zh"
            maxlength="1000"
            class="h-10 rounded-lg border border-edge bg-surface-base px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>
        <div class="flex flex-col gap-1">
          <label class="catalog-section-label" for="contrib-scientific">学名</label>
          <input
            id="contrib-scientific"
            v-model.trim="form.scientific_name"
            maxlength="500"
            class="h-10 rounded-lg border border-edge bg-surface-base px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>
        <div class="flex flex-col gap-1">
          <label class="catalog-section-label" for="contrib-family">科</label>
          <input
            id="contrib-family"
            v-model.trim="form.family_zh"
            maxlength="200"
            class="h-10 rounded-lg border border-edge bg-surface-base px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>
        <div class="flex flex-col gap-1 sm:col-span-2">
          <label class="catalog-section-label" for="contrib-genus">属</label>
          <input
            id="contrib-genus"
            v-model.trim="form.genus_zh"
            maxlength="200"
            class="h-10 rounded-lg border border-edge bg-surface-base px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
        </div>
        <div class="flex flex-col gap-1 sm:col-span-2">
          <label class="catalog-section-label" for="contrib-aliases">别名（每行一个，或中文顿号分隔）</label>
          <textarea
            id="contrib-aliases"
            v-model="aliasesText"
            rows="3"
            class="rounded-lg border border-edge bg-surface-base px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            placeholder="月季&#10;月月红"
          />
        </div>
      </div>

      <div class="flex flex-col gap-1">
        <label class="catalog-section-label" for="contrib-body">正文修订（Markdown）</label>
        <textarea
          id="contrib-body"
          v-model="form.body_zh"
          rows="14"
          class="rounded-lg border border-edge bg-surface-base px-3 py-2 font-mono text-sm leading-relaxed outline-none focus-visible:ring-2 focus-visible:ring-primary"
          placeholder="在此填写修订后的百科正文…"
        />
      </div>

      <div class="flex flex-wrap gap-3 border-t border-edge/80 pt-4">
        <button
          type="submit"
          class="ui-btn-primary min-h-11"
          :disabled="busy || !canSubmit"
        >
          {{ busy ? '提交中…' : '提交审核' }}
        </button>
        <NuxtLink
          class="ui-btn-secondary min-h-11"
          :to="`/p/${slug}`"
        >
          取消
        </NuxtLink>
      </div>
    </form>

    <div v-else-if="loadError" class="catalog-filter-panel text-center text-sm text-ink-muted">
      {{ loadError }}
    </div>
    <div v-else-if="!user || pending" class="py-12 text-center text-sm text-ink-muted">
      正在加载…
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ContributionSnapshot } from '~/constants/contribution-api'

definePageMeta({ middleware: 'auth' })

const route = useRoute()
const user = useAuthUser()
const slug = computed(() => String(route.params.slug ?? '').trim())
const { submitContribution } = useContributions()
const { data: apiArticle, error: articleError, pending } = await useArticleDetail(slug)

const articleReady = computed(() => !!apiArticle.value && !pending.value)
const articleTitle = computed(() => apiArticle.value?.title_zh ?? slug.value)
const loadError = computed(() => {
  if (!articleError.value && apiArticle.value)
    return ''
  return '该条目不存在或未发布，无法投稿。'
})

const form = reactive({
  title_zh: '',
  summary_zh: '',
  scientific_name: '',
  family_zh: '',
  genus_zh: '',
  body_zh: '',
})

const aliasesText = ref('')

watch(apiArticle, (article) => {
  if (!article)
    return
  form.title_zh = article.title_zh
  form.summary_zh = article.summary_zh ?? ''
  form.scientific_name = article.scientific_name ?? ''
  form.family_zh = article.family_zh ?? ''
  form.genus_zh = article.genus_zh ?? ''
  form.body_zh = article.body_zh ?? ''
  aliasesText.value = (article.aliases ?? []).join('\n')
}, { immediate: true })

const busy = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const canSubmit = computed(() =>
  Boolean(
    form.body_zh.trim()
    || form.title_zh.trim()
    || form.summary_zh.trim()
    || form.scientific_name.trim()
    || form.family_zh.trim()
    || form.genus_zh.trim()
    || aliasesText.value.trim(),
  ),
)

function parseAliases(raw: string): string[] {
  return raw
    .split(/[\n、,，]/)
    .map(s => s.trim())
    .filter(Boolean)
}

function buildSnapshot(): ContributionSnapshot {
  const snapshot: ContributionSnapshot = {}
  if (form.title_zh.trim())
    snapshot.title_zh = form.title_zh.trim()
  if (form.summary_zh.trim())
    snapshot.summary_zh = form.summary_zh.trim()
  if (form.scientific_name.trim())
    snapshot.scientific_name = form.scientific_name.trim()
  if (form.family_zh.trim())
    snapshot.family_zh = form.family_zh.trim()
  if (form.genus_zh.trim())
    snapshot.genus_zh = form.genus_zh.trim()
  if (form.body_zh.trim())
    snapshot.body_zh = form.body_zh.trim()
  const aliases = parseAliases(aliasesText.value)
  if (aliases.length)
    snapshot.aliases = aliases
  return snapshot
}

async function onSubmit() {
  if (!canSubmit.value || busy.value || !user.value?.email_verified)
    return
  busy.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    await submitContribution(slug.value, buildSnapshot())
    successMessage.value = '已提交审核，可在「我的贡献」查看状态。'
    await navigateTo('/me/contributions')
  }
  catch (err: unknown) {
    const detail = (err as { data?: { detail?: string } })?.data?.detail
    errorMessage.value = typeof detail === 'string' ? mapError(detail) : '提交失败，请稍后重试。'
  }
  finally {
    busy.value = false
  }
}

function mapError(code: string) {
  const map: Record<string, string> = {
    email_not_verified: '请先完成邮箱验证后再投稿。',
    contribution_quota_exceeded: '今日投稿次数已达上限，请明日再试。',
    article_not_found: '条目不存在或未发布。',
    payload_too_large: '修订内容过大，请精简后重试。',
    body_too_long: '正文超出长度限制。',
    snapshot_empty: '请至少填写一项修订内容。',
  }
  return map[code] ?? code
}

useSiteSeo({
  title: computed(() => `投稿 · ${articleTitle.value}`),
  robots: 'noindex, nofollow',
})
</script>
