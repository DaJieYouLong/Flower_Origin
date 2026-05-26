<template>
  <div class="mx-auto max-w-2xl space-y-8 pb-12">
    <header>
      <p class="text-xs font-semibold uppercase tracking-[0.2em] text-primary">改进条目</p>
      <h1 class="mt-2 text-2xl font-semibold text-ink sm:text-3xl">
        投稿修订 · {{ articleTitle }}
      </h1>
      <p class="mt-3 text-sm leading-relaxed text-ink-muted">
        提交后将进入待审核队列；通过后内容会合并到条目
        <NuxtLink class="text-primary underline" :to="`/p/${slug}`">{{ slug }}</NuxtLink>。
      </p>
    </header>

    <form
      v-if="articleReady"
      class="space-y-5 rounded-2xl border border-edge bg-white/80 p-6 sm:p-8"
      @submit.prevent="onSubmit"
    >
      <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
        {{ errorMessage }}
      </p>

      <div class="flex flex-col gap-1">
        <label class="text-xs font-semibold text-ink" for="contrib-title">建议标题（可选）</label>
        <input
          id="contrib-title"
          v-model.trim="form.title_zh"
          maxlength="500"
          class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>

      <div class="flex flex-col gap-1">
        <label class="text-xs font-semibold text-ink" for="contrib-summary">建议摘要（可选）</label>
        <input
          id="contrib-summary"
          v-model.trim="form.summary_zh"
          maxlength="1000"
          class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>

      <div class="flex flex-col gap-1">
        <label class="text-xs font-semibold text-ink" for="contrib-body">正文修订（推荐填写）</label>
        <textarea
          id="contrib-body"
          v-model="form.body_zh"
          rows="12"
          class="rounded-lg border border-edge bg-white/90 px-3 py-2 text-sm leading-relaxed outline-none focus-visible:ring-2 focus-visible:ring-primary"
          placeholder="Markdown 正文…"
        />
      </div>

      <div class="flex flex-wrap gap-3 pt-2">
        <button
          type="submit"
          class="inline-flex min-h-11 items-center rounded-xl bg-primary px-5 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
          :disabled="busy || !canSubmit"
        >
          {{ busy ? '提交中…' : '提交审核' }}
        </button>
        <NuxtLink
          class="inline-flex min-h-11 items-center rounded-xl border border-edge px-5 py-2 text-sm font-medium text-ink hover:border-primary hover:text-primary"
          :to="`/p/${slug}`"
        >
          取消
        </NuxtLink>
      </div>
    </form>

    <div v-else-if="loadError" class="rounded-xl border border-dashed border-edge p-8 text-center text-sm text-ink-muted">
      {{ loadError }}
    </div>
    <div v-else class="py-12 text-center text-sm text-ink-muted">
      正在加载条目…
    </div>
  </div>
</template>

<script setup lang="ts">
import type { ContributionSnapshot } from '~/constants/contribution-api'

definePageMeta({ middleware: 'auth' })

const route = useRoute()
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
  body_zh: '',
})

watch(apiArticle, (article) => {
  if (!article)
    return
  form.title_zh = article.title_zh
  form.summary_zh = article.summary_zh ?? ''
  form.body_zh = article.body_zh ?? ''
}, { immediate: true })

const busy = ref(false)
const errorMessage = ref('')

const canSubmit = computed(() =>
  Boolean(form.body_zh.trim() || form.title_zh.trim() || form.summary_zh.trim()),
)

function buildSnapshot(): ContributionSnapshot {
  const snapshot: ContributionSnapshot = {}
  if (form.title_zh.trim())
    snapshot.title_zh = form.title_zh.trim()
  if (form.summary_zh.trim())
    snapshot.summary_zh = form.summary_zh.trim()
  if (form.body_zh.trim())
    snapshot.body_zh = form.body_zh.trim()
  return snapshot
}

async function onSubmit() {
  if (!canSubmit.value || busy.value)
    return
  busy.value = true
  errorMessage.value = ''
  try {
    await submitContribution(slug.value, buildSnapshot())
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
  }
  return map[code] ?? code
}

useSiteSeo({
  title: computed(() => `投稿 · ${articleTitle.value}`),
  robots: 'noindex, nofollow',
})
</script>
