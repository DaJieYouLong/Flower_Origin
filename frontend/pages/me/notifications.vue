<template>
  <div class="catalog-page space-y-6">
    <CatalogPageHeading
      title="通知中心"
      subtitle="贡献审核结果会显示在此（邮件通知为可选能力，当前以站内提醒为主）。"
    />

    <div
      v-if="pending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      role="status"
    >
      加载中…
    </div>

    <CatalogEmptyState
      v-else-if="error"
      title="通知加载失败"
      description="请稍后重试"
    />

    <template v-else>
      <ul v-if="notifications.length" class="grid gap-3">
        <li
          v-for="item in notifications"
          :key="item.id"
          class="ui-card"
        >
          <div class="ui-card-body space-y-2">
            <p class="text-sm text-ink">
              {{ item.message }}
            </p>
            <p class="text-xs text-ink-muted">
              {{ formatDate(item.reviewed_at) }}
              ·
              <NuxtLink
                class="text-primary hover:underline"
                :to="`/p/${item.article_slug}`"
              >
                {{ item.article_title_zh }}
              </NuxtLink>
            </p>
            <NuxtLink
              v-if="item.state === 'rejected'"
              class="text-xs font-medium text-primary hover:underline"
              :to="`/p/${item.article_slug}/contribute`"
              :prefetch="false"
            >
              修改后再次投稿
            </NuxtLink>
          </div>
        </li>
      </ul>

      <CatalogEmptyState
        v-else
        title="暂无通知"
        description="贡献提交并审结后，通过或驳回结果会出现在这里。"
      >
        <template #actions>
          <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/me/contributions">
            查看我的贡献
          </NuxtLink>
        </template>
      </CatalogEmptyState>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { MeContributionItem } from '~/constants/contribution-api'

definePageMeta({ layout: 'me', middleware: 'auth' })

type NotificationItem = {
  id: string
  article_slug: string
  article_title_zh: string
  state: MeContributionItem['state']
  reviewed_at: string
  message: string
}

const { listMyContributions } = useContributions()

const { data, pending, error } = await useAsyncData(
  'me-notifications',
  () => listMyContributions(1, 100),
)

const notifications = computed((): NotificationItem[] => {
  const items = data.value?.items ?? []
  return items
    .filter((item): item is MeContributionItem & { reviewed_at: string } => Boolean(item.reviewed_at))
    .sort((a, b) => b.reviewed_at.localeCompare(a.reviewed_at))
    .map(item => ({
      id: item.id,
      article_slug: item.article_slug,
      article_title_zh: item.article_title_zh,
      state: item.state,
      reviewed_at: item.reviewed_at,
      message: buildMessage(item),
    }))
})

function buildMessage(item: MeContributionItem) {
  if (item.state === 'approved')
    return `你对「${item.article_title_zh}」的投稿已通过审核并合并发布。`
  if (item.state === 'rejected') {
    const reason = item.reject_reason?.trim()
    return reason
      ? `你对「${item.article_title_zh}」的投稿已被驳回：${reason}`
      : `你对「${item.article_title_zh}」的投稿已被驳回。`
  }
  return `你对「${item.article_title_zh}」的投稿状态已更新。`
}

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

useSiteSeo({
  title: '通知',
  robots: 'noindex, nofollow',
})
</script>
