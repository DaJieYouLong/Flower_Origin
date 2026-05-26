<template>
  <div class="space-y-10 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute -left-14 top-10 h-40 w-40 rounded-full bg-primary-muted/50 blur-3xl"
        aria-hidden="true"
      />
      <div
        class="pointer-events-none absolute -right-6 -bottom-14 h-48 w-48 rounded-full bg-primary/12 blur-3xl"
        aria-hidden="true"
      />
      <div class="relative border-l-[3px] border-primary pl-6 sm:pl-8">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          百科浏览 · FR-BROWSE-01
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          按标签与分类浏览条目
        </h1>
        <p class="mt-4 max-w-prose text-base leading-relaxed text-ink-muted">
          列表来自 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">GET /api/v1/articles</code>，
          支持 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">tag</code>、
          <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">page</code> 等 query 守恒（见《前端路由》§2.2）。
        </p>
      </div>
    </header>

    <section aria-labelledby="browse-filter-heading">
      <h2 id="browse-filter-heading" class="sr-only">
        标签筛选
      </h2>
      <div class="flex flex-wrap items-center gap-2 sm:gap-3">
        <span class="w-full shrink-0 text-xs font-semibold uppercase tracking-[0.16em] text-ink-muted sm:w-auto">
          标签
        </span>
        <NuxtLink
          :to="buildBrowseLocation({ page: 1, tag: undefined })"
          replace
          class="inline-flex min-h-[44px] items-center rounded-full px-4 py-2 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          :class="
            !tag
              ? 'bg-primary text-[rgb(40_45_38)] shadow-sm ring-2 ring-primary/40'
              : 'bg-surface-elevated text-ink-muted ring-1 ring-edge hover:text-primary hover:ring-primary/35'
          "
        >
          全部
        </NuxtLink>
        <NuxtLink
          v-for="chip in BROWSE_TAG_CHIPS"
          :key="chip.slug"
          :to="buildBrowseLocation({ page: 1, tag: chip.slug })"
          replace
          class="inline-flex min-h-[44px] items-center rounded-full px-4 py-2 text-sm font-medium transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
          :class="
            tag === chip.slug
              ? 'bg-primary text-[rgb(40_45_38)] shadow-sm ring-2 ring-primary/40'
              : 'bg-surface-elevated text-ink-muted ring-1 ring-edge hover:text-primary hover:ring-primary/35'
          "
        >
          {{ chip.name_zh }}
        </NuxtLink>
      </div>
    </section>

    <div
      v-if="listPending"
      class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
    >
      正在加载条目列表…
    </div>

    <div
      v-else-if="listError"
      class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
    >
      列表加载失败，请确认后端已启动且已执行迁移与种子。
    </div>

    <template v-else-if="listData">
      <div class="rounded-xl border border-edge bg-surface-elevated/70 px-4 py-3 text-sm leading-relaxed text-ink-muted">
        共 <strong class="font-medium text-ink">{{ listData.total }}</strong> 条已发布条目；
        当前第 <strong class="font-medium text-ink">{{ listData.page }}</strong> /
        {{ listData.total_pages || 1 }} 页
        <template v-if="tag">
          · 标签 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">{{ tag }}</code>
        </template>
      </div>

      <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <CatalogPlantCard
          v-for="row in catalogRows"
          :key="row.slug"
          :record="row"
          variant="browse"
        />
      </div>

      <p
        v-if="catalogRows.length === 0"
        class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
      >
        筛选结果为空，请切换标签或清空筛选。
        <NuxtLink
          class="mt-4 inline-block font-medium text-primary underline-offset-4 hover:underline"
          :to="buildBrowseLocation({ page: 1, tag: undefined })"
          replace
        >
          查看全部
        </NuxtLink>
      </p>

      <nav
        v-if="listData.total_pages > 1"
        class="flex flex-wrap items-center justify-center gap-3 pt-2"
        aria-label="分页"
      >
        <NuxtLink
          v-if="listData.page > 1"
          :to="buildBrowseLocation({ page: listData.page - 1 })"
          replace
          class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink hover:border-primary hover:text-primary"
        >
          上一页
        </NuxtLink>
        <span class="text-sm text-ink-muted">
          第 {{ listData.page }} / {{ listData.total_pages }} 页
        </span>
        <NuxtLink
          v-if="listData.page < listData.total_pages"
          :to="buildBrowseLocation({ page: listData.page + 1 })"
          replace
          class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink hover:border-primary hover:text-primary"
        >
          下一页
        </NuxtLink>
      </nav>
    </template>

    <section
      v-if="listData && !listPending && !listError"
      aria-labelledby="browse-m2-demo-heading"
      class="rounded-xl border border-dashed border-edge bg-surface-elevated/60 px-5 py-6"
    >
      <h2 id="browse-m2-demo-heading" class="text-sm font-semibold text-ink">
        M2 联调示例条目
      </h2>
      <p class="mt-2 text-sm text-ink-muted">
        下列 slug 与后端种子一致，可直接验收收藏、笔记、Markdown 与来源 Tab。
      </p>
      <div class="mt-4 flex flex-wrap gap-2">
        <NuxtLink
          v-for="demoSlug in M2_DEMO_SLUGS"
          :key="demoSlug"
          :to="`/p/${demoSlug}`"
          class="inline-flex min-h-[40px] items-center rounded-full bg-primary-muted/45 px-4 py-2 text-sm font-medium text-ink hover:bg-primary-muted/70 hover:text-primary"
        >
          {{ demoSlug }}
        </NuxtLink>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { BROWSE_TAG_CHIPS } from '~/constants/browse-api'
import { M2_DEMO_SLUGS } from '~/constants/m2-demo-entries'
import { articleSummaryToCatalogRecord } from '~/utils/articleCatalog'

const { tag, listQuery, buildBrowseLocation } = useBrowseQuery()

const { data: listData, pending: listPending, error: listError } = await useArticleList(listQuery)

const catalogRows = computed(() =>
  (listData.value?.items ?? []).map(articleSummaryToCatalogRecord),
)

useSiteSeo({
  title: '百科浏览',
  description: '按标签浏览已发布花卉条目，数据来自 OpenAPI 列表接口。',
})
</script>
