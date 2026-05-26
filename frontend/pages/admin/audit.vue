<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-semibold text-ink">审计日志</h1>
      <p class="mt-2 max-w-2xl text-sm text-ink-muted">
        只读列表，对应 <code class="rounded bg-primary-muted/25 px-1 text-xs">GET /api/v1/admin/audit-log</code>（FR-ADM-07）。
        审核通过、驳回与举报结案等操作会追加写入。
      </p>
    </div>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div v-if="pending" class="text-sm text-ink-muted">
      加载中…
    </div>

    <div v-else class="space-y-4">
      <p class="text-sm text-ink-muted">
        共 {{ total }} 条 · 第 {{ page }} / {{ totalPages || 1 }} 页
      </p>

      <ul v-if="items.length" class="space-y-3">
        <li
          v-for="entry in items"
          :key="entry.id"
          class="rounded-xl border border-edge bg-white/80 p-4"
        >
          <div class="flex flex-wrap items-start justify-between gap-2">
            <div>
              <p class="font-medium text-ink">
                {{ actionLabel(entry.action) }}
                <span class="ml-2 text-sm font-normal text-ink-muted">{{ entry.action }}</span>
              </p>
              <p class="mt-1 text-xs text-ink-muted">
                {{ formatTime(entry.occurred_at) }}
                · 目标 {{ entry.target_type }}
                <code class="rounded bg-surface-base px-1">{{ shortId(entry.target_id) }}</code>
              </p>
              <p v-if="entry.actor_id" class="mt-1 text-xs text-ink-muted">
                操作者 <code class="rounded bg-surface-base px-1">{{ shortId(entry.actor_id) }}</code>
              </p>
            </div>
            <button
              type="button"
              class="text-xs font-medium text-primary underline"
              @click="togglePayload(entry.id)"
            >
              {{ expandedId === entry.id ? '收起' : '查看 payload' }}
            </button>
          </div>
          <pre
            v-if="expandedId === entry.id"
            class="mt-3 max-h-48 overflow-auto rounded-lg bg-surface-base p-3 text-xs text-ink"
          >{{ formatPayload(entry.payload) }}</pre>
        </li>
      </ul>

      <p v-else class="rounded-xl border border-dashed border-edge px-5 py-8 text-center text-sm text-ink-muted">
        尚无审计记录。完成一次贡献审核或举报结案后会出现。
      </p>

      <div v-if="totalPages > 1" class="flex flex-wrap gap-2 pt-2">
        <button
          type="button"
          class="rounded-lg border border-edge px-4 py-2 text-sm disabled:opacity-50"
          :disabled="page <= 1 || loadingPage"
          @click="goPage(page - 1)"
        >
          上一页
        </button>
        <button
          type="button"
          class="rounded-lg border border-edge px-4 py-2 text-sm disabled:opacity-50"
          :disabled="page >= totalPages || loadingPage"
          @click="goPage(page + 1)"
        >
          下一页
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import {
  AUDIT_ACTION_LABELS,
  type AuditLogItem,
} from '~/constants/contribution-api'

definePageMeta({ layout: 'admin', middleware: 'admin' })

const { listAuditLog } = useAdminAudit()

const items = ref<AuditLogItem[]>([])
const page = ref(1)
const pageSize = 50
const total = ref(0)
const totalPages = ref(0)
const pending = ref(true)
const loadingPage = ref(false)
const errorMessage = ref('')
const expandedId = ref<string | null>(null)

function actionLabel(action: string) {
  return AUDIT_ACTION_LABELS[action] ?? action
}

function shortId(id: string) {
  return id.length > 8 ? `${id.slice(0, 8)}…` : id
}

function formatTime(iso: string) {
  return iso.replace('T', ' ').slice(0, 19)
}

function formatPayload(payload: Record<string, unknown>) {
  return JSON.stringify(payload, null, 2)
}

function togglePayload(id: string) {
  expandedId.value = expandedId.value === id ? null : id
}

async function load(pageNum: number) {
  loadingPage.value = true
  try {
    const res = await listAuditLog(pageNum, pageSize)
    items.value = res.items
    page.value = res.page
    total.value = res.total
    totalPages.value = res.total_pages
    expandedId.value = null
  }
  catch {
    errorMessage.value = '加载审计日志失败。'
  }
  finally {
    pending.value = false
    loadingPage.value = false
  }
}

function goPage(next: number) {
  void load(next)
}

onMounted(() => load(1))

useSiteSeo({
  title: '审计日志',
  robots: 'noindex, nofollow',
})
</script>
