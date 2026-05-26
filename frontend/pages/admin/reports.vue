<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-semibold text-ink">举报管理</h1>
      <p class="mt-2 text-sm text-ink-muted">处理 open / in_progress 举报；结案后写入审计日志。</p>
    </div>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div v-if="pending" class="text-sm text-ink-muted">加载中…</div>

    <ul v-else-if="items.length" class="space-y-4">
      <li
        v-for="item in items"
        :key="item.id"
        class="rounded-xl border border-edge bg-white/80 p-5"
      >
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div>
            <p class="font-medium text-ink">
              {{ item.target_type }} · {{ item.reason }}
            </p>
            <p class="mt-1 text-xs text-ink-muted">
              目标 ID：{{ item.target_id }}
              <span v-if="item.reporter_email"> · 举报人 {{ item.reporter_email }}</span>
            </p>
            <p v-if="item.description" class="mt-2 text-sm text-ink-muted">
              {{ item.description }}
            </p>
          </div>
          <span class="rounded-full bg-surface-elevated px-3 py-1 text-xs font-medium text-ink-muted">
            {{ item.status }}
          </span>
        </div>
        <form
          v-if="item.status !== 'closed'"
          class="mt-4 flex flex-wrap items-end gap-3 border-t border-edge pt-4"
          @submit.prevent="() => closeItem(item.id)"
        >
          <div class="min-w-[240px] flex-1">
            <label class="text-xs font-semibold text-ink" :for="`note-${item.id}`">结案说明</label>
            <input
              :id="`note-${item.id}`"
              v-model="closeNotes[item.id]"
              required
              maxlength="2000"
              class="mt-1 h-10 w-full rounded-lg border border-edge px-3 text-sm outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <button
            type="submit"
            class="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-[rgb(40_45_38)] disabled:opacity-60"
            :disabled="closingId === item.id"
          >
            {{ closingId === item.id ? '处理中…' : '结案' }}
          </button>
        </form>
        <p v-else-if="item.resolution_note" class="mt-3 text-sm text-ink-muted">
          结案说明：{{ item.resolution_note }}
        </p>
      </li>
    </ul>

    <p v-else class="rounded-xl border border-dashed border-edge px-5 py-8 text-center text-sm text-ink-muted">
      暂无待处理举报。
    </p>
  </div>
</template>

<script setup lang="ts">
import type { AdminReportItem } from '~/constants/contribution-api'

definePageMeta({ layout: 'admin', middleware: 'admin' })

const { listReports, closeReport } = useAdminContributions()
const items = ref<AdminReportItem[]>([])
const pending = ref(true)
const errorMessage = ref('')
const closeNotes = reactive<Record<string, string>>({})
const closingId = ref<string | null>(null)

async function loadReports() {
  pending.value = true
  try {
    const res = await listReports(1, 50, 'open')
    items.value = res.items
  }
  catch {
    errorMessage.value = '加载举报列表失败。'
  }
  finally {
    pending.value = false
  }
}

async function closeItem(id: string) {
  const note = closeNotes[id]?.trim()
  if (!note)
    return
  closingId.value = id
  try {
    await closeReport(id, note)
    await loadReports()
  }
  catch {
    errorMessage.value = '结案失败。'
  }
  finally {
    closingId.value = null
  }
}

onMounted(loadReports)

useSiteSeo({
  title: '举报管理',
  robots: 'noindex, nofollow',
})
</script>
