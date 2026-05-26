<template>
  <ul class="space-y-4">
    <li
      v-for="(source, index) in sources"
      :key="`${source.source_url}-${index}`"
      class="rounded-xl border border-edge bg-surface-base/70 px-5 py-4"
    >
      <div class="flex flex-wrap items-start justify-between gap-3">
        <div class="min-w-0 space-y-2">
          <a
            :href="source.source_url"
            target="_blank"
            rel="noopener noreferrer"
            class="break-all text-base font-semibold text-primary underline-offset-4 hover:underline"
          >
            {{ formatSourceLabel(source) }}
          </a>
          <p class="break-all text-xs text-ink-muted">
            {{ source.source_url }}
          </p>
        </div>
        <span
          v-if="source.verified_by_admin"
          class="inline-flex shrink-0 rounded-full bg-primary-muted/45 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wide text-ink"
        >
          已核验
        </span>
      </div>
      <dl class="mt-4 grid gap-2 text-sm sm:grid-cols-2">
        <div>
          <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-primary-muted">
            许可协议
          </dt>
          <dd class="mt-1 text-ink">
            {{ source.license }}
          </dd>
        </div>
        <div v-if="formatScrapedAt(source.scraped_at)">
          <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-primary-muted">
            抓取/导入
          </dt>
          <dd class="mt-1 text-ink-muted">
            {{ formatScrapedAt(source.scraped_at) }}
          </dd>
        </div>
        <div v-if="source.source_id">
          <dt class="text-xs font-semibold uppercase tracking-[0.12em] text-primary-muted">
            来源 ID
          </dt>
          <dd class="mt-1 font-mono text-xs text-ink-muted">
            {{ source.source_id }}
          </dd>
        </div>
      </dl>
    </li>
  </ul>
</template>

<script setup lang="ts">
import type { ArticleSource } from '~/constants/article-sources'
import { formatScrapedAt, formatSourceLabel } from '~/constants/article-sources'

defineProps<{
  sources: ArticleSource[]
}>()
</script>
