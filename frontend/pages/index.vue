<template>
  <div class="flex flex-1 flex-col">
    <!-- Hero：整块背景铺满视口；栅格与其它页一致仅控制内容留白 -->
    <section
      aria-label="站点首屏"
      class="relative isolate grid min-h-[100dvh] w-screen max-w-none shrink-0 gap-10 bg-surface-base px-5 py-[max(1.5rem,calc(env(safe-area-inset-bottom)_+_0.75rem))] sm:gap-12 sm:px-8 sm:py-12 lg:min-h-[100dvh] lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:items-center lg:gap-x-10 xl:gap-x-14 xl:gap-y-10 xl:px-14 xl:py-14"
      style="margin-left: calc(50% - 50vw)"
    >
      <!-- 与下方花艺图的首帧衔接 -->
      <div
        class="pointer-events-none absolute inset-x-0 bottom-0 z-[1] h-20 bg-gradient-to-t from-stone-900/14 via-stone-900/5 to-transparent sm:h-28"
        aria-hidden="true"
      />

      <div class="relative z-[2] flex max-w-none flex-col justify-center space-y-7 lg:pr-4">
        <p
          class="text-sm font-semibold uppercase tracking-[0.2em] text-primary"
          v-bind="heroRevealBind(36)"
        >
          植物园图鉴 · 纸质图谱气质
        </p>
        <h1
          class="text-balance text-4xl font-semibold tracking-tight text-ink lg:text-[2.75rem] lg:leading-tight"
          v-bind="heroRevealBind(102)"
        >
          花卉知识图谱与百科条目
        </h1>
        <p
          class="max-w-[65ch] text-[15px] leading-relaxed text-ink-muted"
          v-bind="heroRevealBind(168)"
        >
          在百科与图鉴中查辨识、养护与文化意象；检索请用<strong class="font-medium text-ink">页面顶部</strong>搜索框，回车后进入搜索结果页。
        </p>

        <div class="flex flex-wrap gap-3 pt-1">
          <NuxtLink
            class="inline-flex min-h-11 items-center justify-center rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 active:opacity-95"
            to="/browse"
            v-bind="heroRevealBind(242)"
          >
            百科浏览
          </NuxtLink>
          <NuxtLink
            class="inline-flex min-h-11 items-center justify-center rounded-xl border border-edge bg-surface-elevated px-5 py-2.5 text-sm font-medium text-ink hover:border-primary hover:text-primary active:opacity-95"
            to="/atlas"
            v-bind="heroRevealBind(292)"
          >
            图鉴筛选
          </NuxtLink>
          <NuxtLink
            class="inline-flex min-h-11 items-center justify-center rounded-xl px-5 py-2.5 text-sm font-medium text-ink-muted ring-1 ring-edge hover:bg-surface-elevated hover:text-primary active:opacity-95"
            to="/search"
            v-bind="heroRevealBind(348)"
          >
            打开搜索页
          </NuxtLink>
        </div>
      </div>

      <aside class="relative z-[2] flex min-w-0 items-stretch lg:justify-end">
        <div class="flex w-full max-w-none flex-col justify-center">
          <figure
            class="overflow-hidden rounded-xl bg-primary-muted/20 ring-1 ring-edge/80"
            v-bind="heroRevealBind(188)"
          >
            <img
              src="/images/flower.svg"
              width="1408"
              height="768"
              alt=""
              decoding="async"
              fetchpriority="high"
              class="mx-auto block h-auto w-full max-h-[min(56svh,34rem)] object-contain sm:max-h-[min(52svh,36rem)] lg:max-h-[min(58svh,36rem)]"
              role="presentation"
            >
            <figcaption class="sr-only">首屏图谱风插画占位</figcaption>
          </figure>
          <p
            class="mt-4 flex items-center justify-center gap-2 text-xs leading-relaxed text-ink-muted"
            v-bind="heroRevealBind(392)"
          >
            <span
              aria-hidden="true"
              class="motion-safe:inline-block motion-safe:animate-home-bob-y motion-reduce:animate-none"
            >
              ↓
            </span>
            <span>向下滑动，逐个浏览全屏花艺章节</span>
          </p>
        </div>
      </aside>
    </section>

    <HomeFlowerFullScreenChapter
      v-for="(entry, i) in FEATURED_FLORIOGRAPHY"
      :key="entry.slug"
      :item="entry"
      :prioritize-cover="i === 0"
    />

    <section class="border-t border-edge px-5 py-14 sm:px-8 sm:py-16 lg:px-14 xl:px-16" aria-label="站内更多入口">
      <div class="mx-auto flex max-w-screen-2xl flex-col gap-8 sm:flex-row sm:items-center sm:justify-between">
        <p class="max-w-xl text-sm text-ink-muted">
          想按科属、花期或形态浏览？可从百科浏览或图鉴进入；关键词请用<strong class="font-medium text-ink">页面顶部</strong>搜索框。
        </p>
        <div class="flex flex-wrap gap-3">
          <NuxtLink
            to="/browse"
            class="inline-flex min-h-11 items-center justify-center rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90"
          >
            百科浏览
          </NuxtLink>
          <NuxtLink
            to="/atlas"
            class="inline-flex min-h-11 items-center justify-center rounded-xl border border-edge bg-surface-elevated px-5 py-2.5 text-sm font-medium text-ink hover:border-primary"
          >
            图鉴筛选
          </NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { FEATURED_FLORIOGRAPHY } from '~/constants/home-featured-floriography'

const heroReveal = ref(false)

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
  // 双帧后再显现，避开首帧布局抖动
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
