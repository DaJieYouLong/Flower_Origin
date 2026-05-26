<script setup lang="ts">
import {
  REPORT_REASON_OPTIONS,
  type ReportCreateBody,
  type ReportReason,
} from '~/constants/contribution-api'

const props = defineProps<{
  open: boolean
  articleId: string
  articleTitle: string
}>()

const emit = defineEmits<{
  'update:open': [value: boolean]
  success: []
}>()

const { submitReport } = useReports()

const reason = ref<ReportReason>('misinformation')
const description = ref('')
const busy = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

watch(() => props.open, (isOpen) => {
  if (isOpen) {
    reason.value = 'misinformation'
    description.value = ''
    errorMessage.value = ''
    successMessage.value = ''
  }
})

function close() {
  emit('update:open', false)
}

function mapError(code: string) {
  const map: Record<string, string> = {
    target_not_found: '条目不存在或未发布。',
    description_too_long: '说明文字过长。',
    report_quota_exceeded: '今日举报次数已达上限，请明日再试。',
  }
  return map[code] ?? '提交失败，请稍后重试。'
}

async function onSubmit() {
  if (busy.value)
    return
  busy.value = true
  errorMessage.value = ''
  successMessage.value = ''
  try {
    const body: ReportCreateBody = {
      target_type: 'article',
      target_id: props.articleId,
      reason: reason.value,
      description: description.value.trim() || null,
    }
    await submitReport(body)
    successMessage.value = '举报已提交，感谢反馈。'
    emit('success')
    setTimeout(() => close(), 1200)
  }
  catch (err: unknown) {
    const detail = (err as { data?: { detail?: string } })?.data?.detail
    errorMessage.value = typeof detail === 'string' ? mapError(detail) : mapError('')
  }
  finally {
    busy.value = false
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
        class="w-full max-w-md rounded-2xl border border-edge bg-white p-6 shadow-lg"
        role="dialog"
        aria-modal="true"
        aria-labelledby="report-dialog-title"
      >
        <header class="flex items-start justify-between gap-3">
          <div>
            <h2 id="report-dialog-title" class="text-lg font-semibold text-ink">
              举报条目
            </h2>
            <p class="mt-1 text-sm text-ink-muted">
              {{ articleTitle }}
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

        <form class="mt-6 space-y-4" @submit.prevent="onSubmit">
          <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
            {{ errorMessage }}
          </p>
          <p v-if="successMessage" class="rounded-lg bg-primary-muted/40 px-3 py-2 text-sm text-ink" role="status">
            {{ successMessage }}
          </p>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="report-reason">举报理由</label>
            <select
              id="report-reason"
              v-model="reason"
              required
              class="h-10 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              <option
                v-for="opt in REPORT_REASON_OPTIONS"
                :key="opt.value"
                :value="opt.value"
              >
                {{ opt.label }}
              </option>
            </select>
          </div>

          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="report-desc">补充说明（可选）</label>
            <textarea
              id="report-desc"
              v-model="description"
              rows="4"
              maxlength="2000"
              class="rounded-lg border border-edge bg-white/90 px-3 py-2 text-sm leading-relaxed outline-none focus-visible:ring-2 focus-visible:ring-primary"
              placeholder="请简要说明问题，便于管理员处理…"
            />
          </div>

          <p class="text-xs text-ink-muted">
            匿名或登录均可提交；恶意举报可能受限流拦截。
          </p>

          <div class="flex flex-wrap gap-3 pt-2">
            <button
              type="submit"
              class="inline-flex min-h-10 items-center rounded-xl bg-primary px-5 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
              :disabled="busy || !!successMessage"
            >
              {{ busy ? '提交中…' : '提交举报' }}
            </button>
            <button
              type="button"
              class="inline-flex min-h-10 items-center rounded-xl border border-edge px-5 py-2 text-sm font-medium text-ink hover:border-primary hover:text-primary"
              @click="close"
            >
              取消
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>
