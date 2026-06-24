<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-semibold text-ink">审核队列</h1>
      <p class="mt-2 max-w-2xl text-sm text-ink-muted">
        并排比对当前条目与候选快照；通过后内容将合并发布。
      </p>
    </div>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div class="grid gap-6 lg:grid-cols-[280px_1fr]">
      <aside class="space-y-2">
        <p class="text-xs font-semibold uppercase tracking-[0.14em] text-ink-muted">待审列表</p>
        <button
          v-for="item in queueItems"
          :key="item.id"
          type="button"
          class="block w-full rounded-lg border px-3 py-2 text-left text-sm transition"
          :class="item.id === selectedId ? 'border-primary bg-primary-muted/30' : 'border-edge hover:border-primary/50'"
          @click="selectItem(item.id)"
        >
          <span class="font-medium text-ink">{{ item.article_title_zh }}</span>
          <span class="mt-1 block text-xs text-ink-muted">{{ item.submitter_email }}</span>
        </button>
        <p v-if="!queueItems.length && !listPending" class="text-sm text-ink-muted">
          暂无待审贡献。
        </p>
      </aside>

      <section v-if="detail" class="space-y-5 rounded-xl border border-edge bg-white/80 p-5">
        <header class="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 class="text-lg font-semibold text-ink">{{ detail.article_title_zh }}</h2>
            <p class="text-xs text-ink-muted">
              {{ detail.submitter_email }} · {{ detail.article_slug }}
            </p>
          </div>
          <div class="flex gap-2">
            <button
              type="button"
              class="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-[rgb(40_45_38)] disabled:opacity-60"
              :disabled="actionBusy"
              @click="onApprove"
            >
              通过
            </button>
            <button
              type="button"
              class="rounded-lg border border-danger px-4 py-2 text-sm font-medium text-danger disabled:opacity-60"
              :disabled="actionBusy"
              @click="showReject = true"
            >
              驳回
            </button>
          </div>
        </header>

        <div class="grid gap-4 md:grid-cols-2">
          <div>
            <h3 class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">当前</h3>
            <pre class="mt-2 max-h-80 overflow-auto rounded-lg bg-surface-base p-3 text-xs text-ink">{{ currentJson }}</pre>
          </div>
          <div>
            <h3 class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">候选快照</h3>
            <pre class="mt-2 max-h-80 overflow-auto rounded-lg bg-surface-base p-3 text-xs text-ink">{{ payloadJson }}</pre>
          </div>
        </div>

        <form v-if="showReject" class="space-y-3 border-t border-edge pt-4" @submit.prevent="onReject">
          <label class="text-xs font-semibold text-ink" for="reject-note">驳回理由（用户可见）</label>
          <textarea
            id="reject-note"
            v-model="rejectNote"
            required
            rows="3"
            maxlength="2000"
            class="w-full rounded-lg border border-edge px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
          />
          <button
            type="submit"
            class="rounded-lg bg-danger px-4 py-2 text-sm font-medium text-white disabled:opacity-60"
            :disabled="actionBusy || !rejectNoteTrimmed"
          >
            确认驳回
          </button>
        </form>
      </section>

      <p v-else-if="!listPending" class="text-sm text-ink-muted">
        请选择左侧待审项查看详情。
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { AdminContributionDetail, AdminContributionListItem } from '~/constants/contribution-api'

definePageMeta({ layout: 'admin', middleware: 'admin' })

const { listContributions, getContribution, approveContribution, rejectContribution } = useAdminContributions()

const queueItems = ref<AdminContributionListItem[]>([])
const selectedId = ref<string | null>(null)
const detail = ref<AdminContributionDetail | null>(null)
const listPending = ref(true)
const actionBusy = ref(false)
const showReject = ref(false)
const rejectNote = ref('')
const rejectNoteTrimmed = computed(() => rejectNote.value.trim())
const errorMessage = ref('')

function formatApiError(err: unknown, fallback: string) {
  const data = (err as { data?: { detail?: string | { msg?: string }[] } })?.data
  const detail = data?.detail
  if (typeof detail === 'string' && detail.length)
    return detail
  if (Array.isArray(detail) && detail[0]?.msg)
    return detail[0].msg
  return fallback
}

const currentJson = computed(() =>
  detail.value ? JSON.stringify(detail.value.current, null, 2) : '',
)
const payloadJson = computed(() =>
  detail.value ? JSON.stringify(detail.value.payload, null, 2) : '',
)

async function loadQueue() {
  listPending.value = true
  try {
    const res = await listContributions(1, 50, 'pending_review')
    queueItems.value = res.items
    if (res.items.length && !selectedId.value) {
      await selectItem(res.items[0].id)
    }
  }
  catch {
    errorMessage.value = '加载审核队列失败。'
  }
  finally {
    listPending.value = false
  }
}

async function selectItem(id: string) {
  selectedId.value = id
  showReject.value = false
  rejectNote.value = ''
  errorMessage.value = ''
  try {
    detail.value = await getContribution(id)
  }
  catch (err: unknown) {
    detail.value = null
    errorMessage.value = formatApiError(err, '加载投稿详情失败。')
  }
}

async function onApprove() {
  if (!selectedId.value || actionBusy.value)
    return
  actionBusy.value = true
  errorMessage.value = ''
  try {
    await approveContribution(selectedId.value)
    selectedId.value = null
    detail.value = null
    await loadQueue()
  }
  catch (err: unknown) {
    errorMessage.value = formatApiError(err, '通过操作失败。')
  }
  finally {
    actionBusy.value = false
  }
}

async function onReject() {
  const note = rejectNoteTrimmed.value
  if (!selectedId.value || !note || actionBusy.value)
    return
  actionBusy.value = true
  errorMessage.value = ''
  try {
    await rejectContribution(selectedId.value, note)
    selectedId.value = null
    detail.value = null
    showReject.value = false
    rejectNote.value = ''
    await loadQueue()
  }
  catch (err: unknown) {
    errorMessage.value = formatApiError(err, '驳回操作失败。')
  }
  finally {
    actionBusy.value = false
  }
}

onMounted(loadQueue)

useSiteSeo({
  title: '审核队列',
  robots: 'noindex, nofollow',
})
</script>
