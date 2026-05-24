<template>
  <!-- 春意浅色 surface + 主色小面积气氛；屏缘半透明暗条软化与上下屏硬切（非深色沉浸区） -->
  <section
    ref="rootEl"
    class="relative isolate min-h-[100dvh] w-screen max-w-none shrink-0 overflow-hidden bg-surface-base [contain:layout]"
    style="margin-left: calc(50% - 50vw)"
    :aria-labelledby="headingId"
    role="article"
  >
    <div
      class="pointer-events-none absolute inset-x-0 top-0 z-[20] h-14 bg-gradient-to-b from-stone-900/10 to-transparent sm:h-16"
      aria-hidden="true"
    />
    <div
      class="pointer-events-none absolute inset-x-0 bottom-0 z-[20] h-[4.5rem] bg-gradient-to-t from-stone-900/10 to-transparent sm:h-[5rem]"
      aria-hidden="true"
    />

    <!-- 浅色纸底 + token 嫩芽气氛 + 微粒（全部为 CSS） -->
    <div class="pointer-events-none absolute inset-0 -z-30 overflow-hidden" aria-hidden="true">
      <div class="absolute inset-0" :style="{ backgroundImage: item.coverFallback }" />
      <div
        class="absolute inset-0 bg-[radial-gradient(ellipse_120%_90%_at_12%_8%,rgb(var(--color-primary)/0.14),transparent_62%)]"
      />
      <div
        class="absolute inset-0 bg-[radial-gradient(ellipse_105%_75%_at_92%_82%,rgb(var(--color-primary-muted)/0.2),transparent_56%)]"
      />
      <div
        class="absolute inset-0 bg-[linear-gradient(102deg,rgb(255_255_252/0.35)_0%,transparent_42%,transparent_58%,rgb(var(--color-primary)/0.05)_100%)]"
      />
      <div class="absolute inset-0 bg-gradient-to-b from-white/25 via-transparent to-primary-muted/[0.12]" />
      <div class="pointer-events-none absolute inset-0 bg-home-flora-grain opacity-[0.05] mix-blend-multiply" />
    </div>

    <!-- 桌面：宽幅略大于旧版以减少 cover 左右裁切，但不过分占屏 -->
    <!-- 插画与左侧正文同为 bottom 对齐 + 相同 pb；入场动效 -->
    <div
      class="pointer-events-none absolute inset-x-3 bottom-0 top-auto z-[5] flex items-end justify-end pb-14 motion-safe:transition-[opacity] motion-safe:duration-700 motion-safe:ease-out sm:pb-16 lg:pb-20 max-md:pr-1 md:inset-x-auto md:left-auto md:right-[clamp(0.25rem,1vw,1rem)] motion-reduce:opacity-100"
      :class="entered ? 'opacity-100' : 'opacity-[0.88]'"
      aria-hidden="true"
    >
      <div
        class="relative overflow-hidden rounded-2xl bg-surface-elevated shadow-[0_14px_36px_-14px_rgb(62_53_53/0.18)] ring-1 ring-edge motion-reduce:translate-y-0 motion-reduce:scale-100 motion-reduce:opacity-100 max-md:h-[min(54vh,32rem)] max-md:w-[min(86vw,26rem)] md:ml-auto md:h-[min(76vh,48rem)] md:w-[min(60vw,46rem)] lg:h-[min(78vh,50rem)] lg:w-[min(56vw,50rem)] xl:h-[min(80vh,52rem)] xl:w-[min(54vw,54rem)]"
        :class="entered ? 'motion-safe:animate-home-cover-enter' : 'motion-safe:-translate-y-8 motion-safe:scale-[0.985] motion-safe:opacity-[0.78]'"
      >
        <img
          v-if="!coverBroken"
          :src="item.coverPhoto"
          alt=""
          class="pointer-events-none absolute inset-0 box-border h-full w-full select-none object-cover object-center motion-safe:will-change-transform motion-reduce:will-change-auto"
          sizes="(max-width:768px) 380px,(max-width:1400px) 720px,900px"
          :style="{ ...coverHueStyle, ...coverScrollStyle }"
          decoding="async"
          :loading="prioritizeCover ? 'eager' : 'lazy'"
          :fetchpriority="prioritizeCover ? 'high' : 'low'"
          draggable="false"
          width="880"
          height="880"
          @error="coverBroken = true"
        >
      </div>
    </div>

    <!-- 右侧极淡萌芽光，托住插画区 -->
    <div
      class="pointer-events-none absolute inset-y-0 right-0 z-[6] hidden w-[min(52%,560px)] bg-gradient-to-l from-primary-muted/35 via-primary-muted/10 to-transparent md:block"
      aria-hidden="true"
    />

    <!-- 左侧薄纱：用纸白托起正文可读性（非深色电影条） -->
    <div
      class="pointer-events-none absolute inset-y-0 left-0 z-[8] w-[88%] bg-gradient-to-r from-white/92 from-0% via-white/45 via-[40%] to-transparent to-100% md:w-[min(76%,54rem)] md:via-[44%]"
      aria-hidden="true"
    />

    <!-- 正文：始终在左侧对齐；入场与右侧画框节奏略错开 -->
    <div
      class="relative z-10 mx-auto flex min-h-[100dvh] w-full max-w-screen-2xl flex-col items-start justify-end px-5 pb-14 pt-[calc(env(safe-area-inset-top)_+_4rem)] text-left sm:px-8 sm:pb-16 lg:max-w-screen-2xl lg:px-14 lg:pb-20 xl:px-16 motion-reduce:translate-y-0 motion-reduce:opacity-100"
      :class="entered ? 'motion-safe:animate-home-rise-soft motion-safe:[animation-delay:90ms]' : 'motion-safe:-translate-y-6 motion-safe:opacity-[0.82]'"
    >
      <div
        class="relative w-full max-w-xl lg:max-w-[min(36rem,calc(100vw-32rem))] xl:max-w-[min(38rem,calc(100vw-36rem))] 2xl:max-w-[min(38rem,calc(100vw-38rem))] [text-shadow:0_1px_0_rgb(255_255_252/0.6)] motion-safe:will-change-transform motion-reduce:will-change-auto"
        :style="proseScrollStyle"
      >
        <header class="mb-8 flex flex-col gap-4 pb-6">
          <div class="flex min-w-0 flex-col gap-2">
            <p class="text-xs font-semibold uppercase tracking-[0.2em] text-primary">
              策展导读
            </p>
            <h2
              :id="headingId"
              class="text-balance text-4xl font-semibold leading-tight tracking-tight text-ink sm:text-[2.35rem]"
            >
              {{ item.commonName }}
            </h2>
          </div>
        </header>

        <dl class="space-y-8 text-[15px] leading-[1.65]">
          <div>
            <dt class="text-[11px] font-semibold uppercase tracking-[0.16em] text-primary-muted">
              核心习性
            </dt>
            <dd class="mt-2 font-medium text-ink">
              {{ item.coreHabit }}
            </dd>
          </div>
          <div>
            <dt class="text-[11px] font-semibold uppercase tracking-[0.16em] text-primary-muted">
              推荐地区
            </dt>
            <dd class="mt-2 text-ink-muted leading-relaxed">
              {{ item.regionTip }}
            </dd>
          </div>
          <div class="border-l-[3px] border-primary py-1 pl-5">
            <dt class="text-[11px] font-semibold text-primary">
              花语
            </dt>
            <dd class="mt-2 text-lg font-medium text-ink">
              {{ item.floriography }}
            </dd>
          </div>
          <div>
            <dt class="text-[11px] font-semibold uppercase tracking-[0.16em] text-primary-muted">
              内向力
            </dt>
            <dd class="mt-2 text-ink-muted leading-relaxed">
              {{ item.introversion }}
            </dd>
          </div>
        </dl>

        <NuxtLink
          :to="`/p/${item.slug}`"
          class="group mt-10 inline-flex min-h-11 w-fit items-center gap-2 rounded-full bg-primary px-6 py-2.5 text-sm font-semibold text-[rgb(40_45_38)] outline-none transition hover:bg-primary-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-surface-base"
        >
          阅读条目
          <span class="transition group-hover:translate-x-0.5" aria-hidden="true">→</span>
        </NuxtLink>

        <p class="mt-8 max-w-prose border-t border-edge pt-6 text-[12px] leading-relaxed text-ink-muted">
          花语与文化联想非植物学科普定论；占位 slug，正文与数据来源以发布后条目为准。
        </p>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { FeaturedFloriographyEntry } from '~/constants/home-featured-floriography'

const props = withDefaults(
  defineProps<{
    item: FeaturedFloriographyEntry
    prioritizeCover?: boolean
  }>(),
  { prioritizeCover: false },
)

const headingId = computed(() => `home-flower-heading-${props.item.slug}`)

const coverHueStyle = computed(() => {
  if (typeof props.item.coverHueRotateDeg !== 'number')
    return {}
  const d = props.item.coverHueRotateDeg
  return {
    filter: `hue-rotate(${d}deg) saturate(1.06) brightness(1)`,
  }
})

/** 滑动视差（px）：图源在框内轻微漂移，正文反向微移以增强层次 */
const scrollParallax = ref({ img: 0, inner: 0 })

const coverScrollStyle = computed(() => ({
  transform: `translate3d(0, ${scrollParallax.value.img}px, 0)`,
}))

const proseScrollStyle = computed(() => ({
  transform: `translate3d(0, ${scrollParallax.value.inner}px, 0)`,
}))

const rootEl = ref<HTMLElement | null>(null)
const entered = ref(false)
const coverBroken = ref(false)

let sectionObserver: IntersectionObserver | undefined
let parallaxCleanup: (() => void) | undefined
let parallaxRaf = 0

function updateScrollParallax() {
  parallaxRaf = 0
  const host = rootEl.value
  if (!host || typeof window === 'undefined')
    return

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    scrollParallax.value = { img: 0, inner: 0 }
    return
  }

  const r = host.getBoundingClientRect()
  const vh = window.innerHeight || 1
  /** 约在板块中部取样：划过视窗中心时漂移最大 */
  const sampleY = r.top + r.height * 0.36
  const u = (vh * 0.5 - sampleY) / (vh * 0.92)
  const c = Math.max(-1, Math.min(1, u))
  scrollParallax.value = {
    img: c * 16,
    inner: -c * 10,
  }
}

function scheduleScrollParallax() {
  if (typeof window === 'undefined')
    return
  if (parallaxRaf !== 0)
    return
  parallaxRaf = window.requestAnimationFrame(updateScrollParallax)
}

/** 挂载页级滑动视差监听（节流到 rAF）；同一板块仅注册一次 */
function attachScrollParallax() {
  const onMove = () => scheduleScrollParallax()

  window.addEventListener('scroll', onMove, { passive: true })
  window.addEventListener('resize', onMove, { passive: true })
  scheduleScrollParallax()

  return () => {
    window.removeEventListener('scroll', onMove)
    window.removeEventListener('resize', onMove)
    if (parallaxRaf !== 0) {
      window.cancelAnimationFrame(parallaxRaf)
      parallaxRaf = 0
    }
  }
}

onMounted(() => {
  const el = rootEl.value
  const hasIo = typeof window !== 'undefined' && typeof IntersectionObserver !== 'undefined'

  if (typeof window !== 'undefined')
    parallaxCleanup = attachScrollParallax()

  if (!el || !hasIo) {
    entered.value = true
    return
  }

  sectionObserver = new IntersectionObserver(
    (entries) => {
      const [e] = entries
      if (e?.isIntersecting)
        entered.value = true
    },
    {
      threshold: 0.08,
      rootMargin: '0px 0px -8% 0px',
    },
  )

  /** IO 的类型定义与 vue-tsc HTMLElement 推导偶发不完全兼容 */
  sectionObserver.observe(el as unknown as Element)
})

onBeforeUnmount(() => {
  sectionObserver?.disconnect()
  sectionObserver = undefined
  parallaxCleanup?.()
  parallaxCleanup = undefined
})
</script>
