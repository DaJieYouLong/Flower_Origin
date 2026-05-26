<template>
  <div class="space-y-6">
    <h1 class="text-2xl font-semibold text-ink">管理仪表盘</h1>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div v-if="pending" class="text-sm text-ink-muted">加载 KPI…</div>

    <dl v-else-if="summary" class="grid gap-4 sm:grid-cols-3">
      <div class="rounded-xl border border-edge bg-white/80 p-5">
        <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">条目总数</dt>
        <dd class="mt-2 text-3xl font-semibold text-ink">{{ summary.article_count }}</dd>
      </div>
      <div class="rounded-xl border border-edge bg-white/80 p-5">
        <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">待审贡献</dt>
        <dd class="mt-2 text-3xl font-semibold text-primary">{{ summary.pending_contributions }}</dd>
        <NuxtLink class="mt-3 inline-block text-sm text-primary underline" to="/admin/reviews">进入审核队列</NuxtLink>
      </div>
      <div class="rounded-xl border border-edge bg-white/80 p-5">
        <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-ink-muted">未结举报</dt>
        <dd class="mt-2 text-3xl font-semibold text-ink">{{ summary.open_reports }}</dd>
        <NuxtLink class="mt-3 inline-block text-sm text-primary underline" to="/admin/reports">进入举报管理</NuxtLink>
      </div>
    </dl>
  </div>
</template>

<script setup lang="ts">
import type { AdminDashboardSummary } from '~/constants/contribution-api'

definePageMeta({ layout: 'admin', middleware: 'admin' })

const { dashboardSummary } = useAdminContributions()
const summary = ref<AdminDashboardSummary | null>(null)
const pending = ref(true)
const errorMessage = ref('')

onMounted(async () => {
  try {
    summary.value = await dashboardSummary()
  }
  catch {
    errorMessage.value = '加载仪表盘失败。'
  }
  finally {
    pending.value = false
  }
})

useSiteSeo({
  title: '仪表盘',
  robots: 'noindex, nofollow',
})
</script>
