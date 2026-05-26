<template>
  <div class="space-y-10 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute right-0 top-0 h-36 w-2/3 bg-gradient-to-bl from-primary-muted/40 via-transparent to-transparent"
        aria-hidden="true"
      />
      <div class="relative max-w-prose border-l-[3px] border-primary pl-6 sm:pl-8">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          图鉴 · FR-ATLAS-03
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          花期与形态筛选
        </h1>
        <p class="mt-4 text-base leading-relaxed text-ink-muted">
          组合条件可书签分享（《前端路由》§2.3）；数据来自
          <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">GET /api/v1/atlas/articles</code>。
          季节标签多选为 OR，与生活型等字段 AND 组合。
        </p>
      </div>
    </header>

    <div class="grid gap-8 lg:grid-cols-[minmax(0,17.5rem)_minmax(0,1fr)] lg:gap-10">
      <aside
        class="hidden h-fit flex-col rounded-2xl border border-edge bg-surface-elevated/95 p-5 shadow-sm ring-1 ring-edge/60 lg:flex"
        aria-label="图鉴筛选"
      >
        <CatalogAtlasFilterForm />
      </aside>

      <details class="group rounded-2xl border border-edge bg-surface-elevated/95 lg:hidden">
        <summary
          class="flex min-h-[48px] cursor-pointer list-none items-center justify-between gap-4 px-4 py-3 text-sm font-semibold text-ink marker:content-none [&::-webkit-details-marker]:hidden"
        >
          筛选条件
          <span class="rounded-full bg-primary-muted/55 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wide text-primary">展开</span>
        </summary>
        <div class="border-t border-edge p-4">
          <CatalogAtlasFilterForm />
        </div>
      </details>

      <div class="min-w-0 space-y-6">
        <div
          v-if="listPending"
          class="rounded-xl border border-edge bg-surface-elevated py-14 text-center text-sm text-ink-muted"
        >
          正在加载图鉴列表…
        </div>

        <div
          v-else-if="listError"
          class="rounded-xl border border-dashed border-edge bg-surface-elevated px-4 py-8 text-center text-sm text-ink-muted"
        >
          图鉴列表加载失败，请确认后端已执行迁移 005 与 <code class="text-xs">seed_m2_browse.py</code>。
        </div>

        <template v-else-if="listData">
          <div class="flex flex-wrap items-end justify-between gap-4 border-b border-edge pb-4">
            <div>
              <p class="text-xs font-semibold uppercase tracking-[0.16em] text-ink-muted">
                图鉴结果
              </p>
              <p class="mt-2 text-lg font-semibold text-ink">
                {{ listData.total }} 条物种卡片
                <span
                  v-if="hasActiveFilters && listData.total > 0"
                  class="ml-2 text-sm font-normal text-ink-muted"
                >（已收窄）</span>
              </p>
            </div>
            <NuxtLink
              v-if="hasActiveFilters"
              :to="buildAtlasLocation({ page: 1, bloom_season: undefined, plant_habit: undefined })"
              replace
              class="min-h-[44px] shrink-0 rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink transition hover:border-primary hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
              重置筛选
            </NuxtLink>
          </div>

          <div v-if="catalogRows.length" class="grid gap-6 sm:grid-cols-2 xl:grid-cols-3">
            <CatalogPlantCard
              v-for="row in catalogRows"
              :key="row.slug"
              :record="row"
              variant="atlas"
            />
          </div>

          <div
            v-else
            class="rounded-2xl border border-dashed border-edge bg-surface-elevated/70 px-6 py-16 text-center"
          >
            <p class="text-base font-medium text-ink">
              无符合当前筛选的条目
            </p>
            <p class="mx-auto mt-3 max-w-md text-sm leading-relaxed text-ink-muted">
              可重置筛选或放宽条件（例如只选季节、不选生活型）。
            </p>
            <NuxtLink
              :to="buildAtlasLocation({ page: 1, bloom_season: undefined, plant_habit: undefined })"
              replace
              class="mt-8 inline-flex min-h-11 items-center rounded-xl bg-primary px-6 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
            >
              重置筛选
            </NuxtLink>
          </div>

          <nav
            v-if="listData.total_pages > 1"
            class="flex flex-wrap items-center justify-center gap-3 pt-2"
            aria-label="分页"
          >
            <NuxtLink
              v-if="listData.page > 1"
              :to="buildAtlasLocation({ page: listData.page - 1 })"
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
              :to="buildAtlasLocation({ page: listData.page + 1 })"
              replace
              class="inline-flex min-h-10 items-center rounded-xl border border-edge bg-surface-base px-4 text-sm font-medium text-ink hover:border-primary hover:text-primary"
            >
              下一页
            </NuxtLink>
          </nav>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { atlasArticleToCatalogRecord } from '~/utils/articleCatalog'

const { listQuery, hasActiveFilters, buildAtlasLocation } = useAtlasQuery()
const { data: listData, pending: listPending, error: listError } = await useAtlasArticleList(listQuery)

const catalogRows = computed(() =>
  (listData.value?.items ?? []).map(atlasArticleToCatalogRecord),
)

useSiteSeo({
  title: '图鉴',
  description: '按花期季节与生活型筛选植物图鉴，数据来自 OpenAPI 图鉴列表。',
})
</script>
