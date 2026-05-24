<template>
  <div class="space-y-12 pb-14">
    <header
      class="relative overflow-hidden rounded-2xl border border-edge px-6 py-9 shadow-sm ring-1 ring-edge/80 sm:px-10"
    >
      <div
        class="pointer-events-none absolute left-10 top-14 h-40 w-40 rounded-full bg-primary-muted/45 blur-3xl"
        aria-hidden="true"
      />
      <div class="relative max-w-prose">
        <p class="text-xs font-semibold uppercase tracking-[0.22em] text-primary">
          全文搜索 · FR-SEARCH-01
        </p>
        <h1 class="mt-4 text-balance text-3xl font-semibold tracking-tight text-ink sm:text-[2rem]">
          {{ headingTitle }}
        </h1>
        <p class="mt-4 text-base leading-relaxed text-ink-muted">
          后端 <code class="rounded bg-primary-muted/30 px-1.5 py-0.5 text-xs">q</code>、分页与摘要高亮未接入；当前<strong class="font-medium text-ink">仅本地匹配</strong>五种策展条目名称 / 花语 / slug，其它字段与纠错：
          <span class="font-medium text-ink">暂缺</span>。
        </p>
        <p class="mt-3 text-sm text-ink-muted">
          请输入后使用页面<strong class="font-medium text-ink">顶部搜索框</strong>提交 → 跳转本页携带 <code class="rounded bg-edge/35 px-1 text-xs">?q=</code>。
        </p>
      </div>
    </header>

    <!-- 无关键词：引导 -->
    <section v-if="!queryNormalized" aria-labelledby="search-hint-heading" class="space-y-8">
      <h2 id="search-hint-heading" class="text-lg font-semibold text-ink">
        在顶栏提交关键词后会回到本页的 <span class="whitespace-nowrap"><code class="rounded bg-edge/40 px-1.5 py-px text-sm">?q=</code></span>
      </h2>
      <p class="max-w-prose text-sm leading-relaxed text-ink-muted">
        热门词、纠错与同科推荐：<span class="font-medium text-ink">暂缺</span>（FR-SEARCH-04）。可先试读策展精选：
      </p>
      <div class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <CatalogPlantCard
          v-for="row in CURATED_CATALOG"
          :key="row.slug"
          :record="row"
          variant="browse"
        />
      </div>
    </section>

    <!-- 有关键词：占位结果 -->
    <section v-else class="space-y-6">
      <div class="rounded-xl border border-edge bg-surface-elevated/95 px-4 py-4 text-sm leading-relaxed text-ink-muted shadow-sm ring-1 ring-edge/60">
        未启用全文检索；下列为<strong class="font-medium text-ink">策展数据</strong>中与「{{ queryNormalized }}」<strong class="font-medium text-ink">部分匹配</strong>的条目。命中摘要 <code class="rounded bg-edge/35 px-1 text-xs">&lt;mark&gt;</code>：<span class="font-medium text-ink">暂缺</span>。
      </div>

      <div v-if="searchHits.length" class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <CatalogPlantCard
          v-for="row in searchHits"
          :key="row.slug"
          :record="row"
          variant="browse"
        />
      </div>

      <div v-else class="rounded-2xl border border-dashed border-accent-warm/50 bg-accent-warm/10 px-6 py-14 text-center">
        <p class="text-lg font-semibold text-ink">
          策展库中暂无匹配占位
        </p>
        <p class="mx-auto mt-3 max-w-md text-sm leading-relaxed text-ink-muted">
          精简检索词或前往百科浏览／图鉴；真实搜索与<strong class="font-medium text-ink">相关推荐暂缺</strong>。
        </p>
        <div class="mt-8 flex flex-wrap justify-center gap-3">
          <NuxtLink
            class="inline-flex min-h-11 items-center rounded-xl bg-primary px-6 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
            to="/browse"
          >
            百科浏览
          </NuxtLink>
          <NuxtLink
            class="inline-flex min-h-11 items-center rounded-xl border border-edge bg-surface-base px-6 text-sm font-medium text-ink hover:border-primary hover:text-primary"
            to="/atlas"
          >
            打开图鉴
          </NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { CURATED_CATALOG } from '~/constants/curated-catalog'

const route = useRoute()

const queryNormalized = computed(() => {
  const raw = typeof route.query.q === 'string' ? route.query.q.trim() : ''
  return raw.length ? raw : ''
})

const headingTitle = computed(() =>
  queryNormalized.value ? `「${queryNormalized.value}」策展内匹配` : '全站检索',
)

const searchHits = computed(() => {
  const q = queryNormalized.value.toLowerCase()
  if (!q)
    return []
  return CURATED_CATALOG.filter(
    row =>
      row.commonName.toLowerCase().includes(q)
      || row.slug.toLowerCase().includes(q)
      || row.floriography.toLowerCase().includes(q),
  )
})

useSiteSeo({
  title: computed(() => (queryNormalized.value ? `搜索 · ${queryNormalized.value}` : '全站检索')),
  description: '花卉全文检索占位；策展五种本地匹配，完整 PG/jieba 流程待后端。',
})
</script>
