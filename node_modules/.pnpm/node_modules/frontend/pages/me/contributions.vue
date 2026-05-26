<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-3xl font-semibold text-ink">我的贡献</h1>
      <p class="mt-2 text-sm text-ink-muted">
        查看待审、已通过或已驳回的条目修订；驳回原因可在下方查看并重新投稿。
      </p>
    </div>

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div v-if="pending" class="py-8 text-sm text-ink-muted">
      加载中…
    </div>

    <ul v-else-if="items.length" class="space-y-4">
      <li
        v-for="item in items"
        :key="item.id"
        class="rounded-xl border border-edge bg-white/80 p-5"
      >
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div>
            <NuxtLink
              class="text-lg font-semibold text-ink hover:text-primary"
              :to="`/p/${item.article_slug}`"
            >
              {{ item.article_title_zh }}
            </NuxtLink>
            <p class="mt-1 text-xs text-ink-muted">
              提交于 {{ formatDate(item.created_at) }}
              <span v-if="item.reviewed_at"> · 审结于 {{ formatDate(item.reviewed_at) }}</span>
            </p>
          </div>
          <span
            class="rounded-full px-3 py-1 text-xs font-medium"
            :class="stateBadgeClass(item.state)"
          >
            {{ CONTRIBUTION_STATE_LABELS[item.state] }}
          </span>
        </div>
        <p v-if="item.reject_reason" class="mt-3 rounded-lg bg-danger/5 px-3 py-2 text-sm text-danger">
          驳回理由：{{ item.reject_reason }}
        </p>
        <div class="mt-4">
          <NuxtLink
            class="text-sm font-medium text-primary underline"
            :to="`/p/${item.article_slug}/contribute`"
          >
            再次投稿
          </NuxtLink>
        </div>
      </li>
    </ul>

    <p v-else class="rounded-xl border border-dashed border-edge px-5 py-8 text-center text-sm text-ink-muted">
      尚无贡献记录。在条目页点击「投稿」即可提交修订。
    </p>
  </div>
</template>

<script setup lang="ts">
import {
  CONTRIBUTION_STATE_LABELS,
  type ContributionState,
  type MeContributionItem,
} from '~/constants/contribution-api'

definePageMeta({ layout: 'me', middleware: 'auth' })

const { listMyContributions } = useContributions()
const items = ref<MeContributionItem[]>([])
const pending = ref(true)
const errorMessage = ref('')

function formatDate(iso: string) {
  return iso.slice(0, 10)
}

function stateBadgeClass(state: ContributionState) {
  if (state === 'approved')
    return 'bg-primary-muted/50 text-primary'
  if (state === 'rejected')
    return 'bg-danger/10 text-danger'
  return 'bg-surface-elevated text-ink-muted'
}

onMounted(async () => {
  try {
    const res = await listMyContributions()
    items.value = res.items
  }
  catch {
    errorMessage.value = '加载贡献列表失败。'
  }
  finally {
    pending.value = false
  }
})

useSiteSeo({
  title: '我的贡献',
  robots: 'noindex, nofollow',
})
</script>
