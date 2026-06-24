<template>
  <div class="catalog-page space-y-6">
    <CatalogPageHeading
      title="我的贡献"
      subtitle="查看待审、已通过或已驳回的条目修订；驳回后可查看理由并再次投稿。"
    />

    <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
      {{ errorMessage }}
    </p>

    <div
      v-if="pending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      role="status"
    >
      加载中…
    </div>

    <template v-else-if="data">
      <CatalogResultsBar
        :total="filteredItems.length"
        :page="1"
        :total-pages="1"
        :context="filterLabel"
      />

      <div class="flex flex-wrap gap-2">
        <button
          v-for="opt in filterOptions"
          :key="opt.value"
          type="button"
          class="ui-chip-sm"
          :class="activeFilter === opt.value ? 'ui-chip-on' : 'ui-chip-off'"
          @click="activeFilter = opt.value"
        >
          {{ opt.label }}
        </button>
      </div>

      <ul v-if="filteredItems.length" class="grid gap-3">
        <li
          v-for="item in filteredItems"
          :key="item.id"
          class="ui-card"
        >
          <div class="ui-card-body space-y-3">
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
                class="ui-tag shrink-0"
                :class="stateBadgeClass(item.state)"
              >
                {{ CONTRIBUTION_STATE_LABELS[item.state] }}
              </span>
            </div>
            <p
              v-if="item.reject_reason"
              class="rounded-lg bg-danger/5 px-3 py-2 text-sm text-danger"
            >
              驳回理由：{{ item.reject_reason }}
            </p>
            <div>
              <NuxtLink
                class="text-xs font-medium text-primary hover:underline"
                :to="`/p/${item.article_slug}/contribute`"
                :prefetch="false"
              >
                {{ item.state === 'rejected' ? '修改后再次投稿' : '再次投稿' }}
              </NuxtLink>
            </div>
          </div>
        </li>
      </ul>

      <CatalogEmptyState
        v-else
        :title="emptyTitle"
        :description="emptyDescription"
      >
        <template #actions>
          <NuxtLink class="ui-btn-secondary ui-btn-sm" to="/browse">
            去百科浏览
          </NuxtLink>
        </template>
      </CatalogEmptyState>
    </template>
  </div>
</template>

<script setup lang="ts">
import {
  CONTRIBUTION_STATE_LABELS,
  type ContributionState,
  type MeContributionItem,
} from '~/constants/contribution-api'

definePageMeta({ layout: 'me', middleware: 'auth' })

type FilterValue = 'all' | ContributionState

const filterOptions: { value: FilterValue, label: string }[] = [
  { value: 'all', label: '全部' },
  { value: 'pending_review', label: '待审核' },
  { value: 'approved', label: '已通过' },
  { value: 'rejected', label: '已驳回' },
]

const activeFilter = ref<FilterValue>('all')
const errorMessage = ref('')

const { listMyContributions } = useContributions()

const { data, pending, error } = await useAsyncData(
  'me-contributions',
  () => listMyContributions(1, 100),
)

watch(error, (e) => {
  errorMessage.value = e ? '加载贡献列表失败。' : ''
})

const filteredItems = computed(() => {
  const items = data.value?.items ?? []
  if (activeFilter.value === 'all')
    return items
  return items.filter(item => item.state === activeFilter.value)
})

const filterLabel = computed(() => {
  const opt = filterOptions.find(o => o.value === activeFilter.value)
  return opt && opt.value !== 'all' ? opt.label : ''
})

const emptyTitle = computed(() =>
  activeFilter.value === 'all' ? '尚无贡献记录' : `暂无「${filterLabel.value}」记录`,
)

const emptyDescription = computed(() =>
  activeFilter.value === 'all'
    ? '在条目页点击「投稿」即可提交修订。'
    : '切换其他状态查看，或去条目页发起新投稿。',
)

function formatDate(iso: string) {
  return new Date(iso).toLocaleString('zh-CN', { timeZone: 'UTC' })
}

function stateBadgeClass(state: ContributionState) {
  if (state === 'approved')
    return 'bg-primary-muted/50 text-primary'
  if (state === 'rejected')
    return 'bg-danger/10 text-danger'
  return 'bg-surface-elevated text-ink-muted'
}

useSiteSeo({
  title: '我的贡献',
  robots: 'noindex, nofollow',
})
</script>
