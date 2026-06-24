<template>
  <div class="flex flex-1 flex-col">
    <section
      aria-label="站点首屏"
      class="relative isolate flex min-h-[100dvh] w-screen max-w-none shrink-0 flex-col items-center justify-center overflow-hidden px-5 py-[max(2rem,calc(env(safe-area-inset-bottom)_+_1rem))] sm:px-8 lg:px-14"
      style="margin-left: calc(50% - 50vw)"
    >
      <!-- flower.svg 全屏背景 -->
      <div
        class="home-hero-bg pointer-events-none absolute inset-0"
        aria-hidden="true"
      />
      <div class="home-glass-scrim" aria-hidden="true" />
      <div class="home-glass-scrim-radial" aria-hidden="true" />
      <div class="home-glass-scrim-edge-bottom z-[1]" aria-hidden="true" />

      <!-- 居中内容 -->
      <div class="relative z-[2] flex w-full max-w-3xl flex-col items-center text-center">
        <p
          class="text-sm font-semibold uppercase tracking-[0.2em] text-primary"
          v-bind="heroRevealBind(36)"
        >
          植物园图鉴 · 纸质图谱气质
        </p>

        <h1
          class="mt-5 text-balance text-4xl font-semibold tracking-tight text-ink sm:text-5xl sm:leading-tight"
          v-bind="heroRevealBind(102)"
        >
          花卉知识图谱与百科条目
        </h1>

        <p
          class="mt-5 max-w-xl text-[15px] leading-relaxed text-ink-muted"
          v-bind="heroRevealBind(168)"
        >
          辨识、养护与文化意象，一站查阅
        </p>

        <form
          class="mt-8 w-full max-w-xl"
          role="search"
          v-bind="heroRevealBind(220)"
          @submit.prevent="onHeroSearch"
        >
          <label class="sr-only" for="hero-search">全站检索</label>
          <div class="flex flex-col gap-2 sm:flex-row sm:items-center">
            <div class="relative min-w-0 flex-1">
              <input
                id="hero-search"
                v-model.trim="heroQuery"
                type="search"
                name="q"
                maxlength="128"
                placeholder="搜索花卉名称、百科关键词…"
                autocomplete="off"
                class="h-12 w-full rounded-xl border border-edge/80 bg-surface-elevated/80 pl-11 pr-4 text-sm text-ink shadow-sm outline-none placeholder:text-ink-muted backdrop-blur-md focus-visible:ring-2 focus-visible:ring-primary"
              >
              <svg
                class="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                aria-hidden="true"
              >
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
            </div>
            <button type="submit" class="ui-btn-primary h-12 shrink-0 px-6 sm:min-w-[6.5rem]">
              搜索
            </button>
          </div>
        </form>

        <div
          class="mt-6 flex flex-wrap items-center justify-center gap-3"
          v-bind="heroRevealBind(292)"
        >
          <NuxtLink class="ui-btn-secondary min-h-11" to="/browse">
            百科浏览
          </NuxtLink>
          <NuxtLink class="ui-btn-secondary min-h-11" to="/atlas">
            图鉴筛选
          </NuxtLink>
          <NuxtLink class="ui-btn-secondary min-h-11" to="/calendar">
            花历
          </NuxtLink>
        </div>

        <p
          class="mt-10 flex items-center justify-center gap-2 text-xs text-ink-muted"
          v-bind="heroRevealBind(360)"
        >
          <span
            aria-hidden="true"
            class="motion-safe:inline-block motion-safe:animate-home-bob-y motion-reduce:animate-none"
          >
            ↓
          </span>
          <span>向下滑动，浏览精选花艺章节</span>
        </p>
      </div>
    </section>

    <HomeFlowerFullScreenChapter
      v-for="entry in featuredChapters"
      :key="entry.slug"
      :item="entry"
    />

    <section
      class="relative isolate overflow-hidden border-t border-edge/40 bg-white px-5 py-14 sm:px-8 sm:py-16 lg:px-14 xl:px-16"
      aria-label="站内更多入口"
      style="margin-left: calc(50% - 50vw); width: 100vw; max-width: none"
    >
      <div class="home-hero-bg pointer-events-none absolute inset-0 opacity-40" aria-hidden="true" />
      <div class="home-glass-scrim" aria-hidden="true" />
      <div class="home-glass-scrim-radial" aria-hidden="true" />
      <div class="home-glass-panel relative z-10 mx-auto flex max-w-screen-2xl flex-col items-center gap-6 p-6 text-center sm:flex-row sm:justify-between sm:p-8 sm:text-left">
        <p class="max-w-xl text-sm text-ink-muted">
          按科属、花期或形态浏览，发现更多花卉条目
        </p>
        <div class="flex flex-wrap justify-center gap-3 sm:justify-end">
          <NuxtLink to="/browse" class="ui-btn-primary min-h-11">
            百科浏览
          </NuxtLink>
          <NuxtLink to="/atlas" class="ui-btn-secondary min-h-11">
            图鉴筛选
          </NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
const { data: featuredData } = await useHomeFeaturedChapters()
const featuredChapters = computed(() => featuredData.value ?? [])

const heroQuery = ref('')
const router = useRouter()
const heroReveal = ref(false)

function onHeroSearch() {
  if (!heroQuery.value) {
    navigateTo('/search')
    return
  }
  router.push({ path: '/search', query: { q: heroQuery.value } })
}

/** 首屏递进显现：仅 motion-safe；motion-reduce 保持静态不透明 */
function heroRevealBind(delayMs: number) {
  const on = heroReveal.value
  return {
    class: [
      'motion-safe:transition-[opacity,transform]',
      'motion-safe:duration-[840ms]',
      'motion-safe:ease-[cubic-bezier(0.22,1,0.36,1)]',
      'motion-reduce:opacity-100 motion-reduce:translate-y-0',
      on ? 'translate-y-0 opacity-100' : 'motion-safe:-translate-y-5 motion-safe:opacity-[0.74]',
    ],
    style: { transitionDelay: `${delayMs}ms` },
  }
}

function enableHomeSmoothScroll() {
  if (typeof document !== 'undefined')
    document.documentElement.classList.add('home-smooth-scroll')
}

function disableHomeSmoothScroll() {
  if (typeof document !== 'undefined')
    document.documentElement.classList.remove('home-smooth-scroll')
}

onMounted(() => {
  enableHomeSmoothScroll()
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      heroReveal.value = true
    })
  })
})
onBeforeUnmount(disableHomeSmoothScroll)

useSiteSeo({
  title: '首页',
  description: '花卉知识图谱、百科条目与花语文化导读。',
  canonicalPath: '/',
})
</script>
