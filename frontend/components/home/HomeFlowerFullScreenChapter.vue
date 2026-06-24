<template>
  <section
    ref="rootEl"
    class="relative isolate min-h-[100dvh] w-screen max-w-none shrink-0 overflow-hidden bg-white [contain:layout]"
    style="margin-left: calc(50% - 50vw)"
    :aria-labelledby="headingId"
    role="article"
  >
    <!-- 章节封面：全屏背景图 -->
    <div
      v-if="item.coverPhoto && !coverBroken"
      class="home-chapter-bg"
      :style="chapterBgStyle"
      aria-hidden="true"
    />
    <div
      v-else
      class="home-chapter-bg home-hero-bg"
      aria-hidden="true"
    />
    <img
      v-if="item.coverPhoto && !coverBroken"
      :src="item.coverPhoto"
      alt=""
      class="sr-only"
      @error="coverBroken = true"
    >

    <!-- 白色玻璃朦胧层 -->
    <div class="home-glass-scrim" aria-hidden="true" />
    <div class="home-glass-scrim-radial" aria-hidden="true" />
    <div class="home-glass-scrim-edge-top" aria-hidden="true" />
    <div class="home-glass-scrim-edge-bottom" aria-hidden="true" />

    <!-- 居中文案 -->
    <div
      class="relative z-10 mx-auto flex min-h-[100dvh] w-full max-w-3xl flex-col items-center justify-center px-5 py-[max(2rem,calc(env(safe-area-inset-bottom)_+_1rem))] text-center sm:px-8 motion-reduce:translate-y-0 motion-reduce:opacity-100"
      :class="entered ? 'motion-safe:animate-home-rise-soft motion-safe:[animation-delay:90ms]' : 'motion-safe:-translate-y-6 motion-safe:opacity-[0.82]'"
    >
      <div
        class="home-glass-panel w-full p-6 sm:p-8 motion-safe:will-change-transform motion-reduce:will-change-auto"
        :style="proseScrollStyle"
      >
        <header class="mb-6 flex flex-col gap-4 pb-4">
          <p
            v-if="item.epigraph?.trim()"
            class="text-balance text-lg font-medium leading-snug tracking-wide text-ink/90 sm:text-xl"
          >
            {{ item.epigraph }}
          </p>
          <h2
            :id="headingId"
            class="text-balance text-4xl font-semibold leading-tight tracking-tight text-ink sm:text-[2.35rem]"
          >
            {{ item.displayName }}
          </h2>
        </header>

        <div class="space-y-6 text-left text-[15px] leading-[1.65]">
          <div
            v-if="item.floriography?.trim()"
            class="border-l-[3px] border-primary py-1 pl-5"
          >
            <p class="text-[11px] font-semibold text-primary">
              花语
            </p>
            <p class="mt-2 text-lg font-medium text-ink">
              {{ item.floriography }}
            </p>
          </div>

          <p
            v-if="item.whisper?.trim()"
            class="text-base leading-relaxed text-ink-muted"
          >
            {{ item.whisper }}
          </p>

          <p
            v-if="item.persona?.trim()"
            class="leading-relaxed text-ink-muted"
          >
            {{ item.persona }}
          </p>

          <dl class="space-y-5 border-t border-edge/60 pt-5">
            <div v-if="item.habitWhisper?.trim()">
              <dt class="text-[11px] font-semibold uppercase tracking-[0.16em] text-primary-muted">
                它如何生长
              </dt>
              <dd class="mt-2 font-medium text-ink">
                {{ item.habitWhisper }}
              </dd>
            </div>
            <div v-if="item.regionWhisper?.trim()">
              <dt class="text-[11px] font-semibold uppercase tracking-[0.16em] text-primary-muted">
                它在哪里
              </dt>
              <dd class="mt-2 leading-relaxed text-ink-muted">
                {{ item.regionWhisper }}
              </dd>
            </div>
          </dl>
        </div>

        <NuxtLink
          :to="`/p/${item.slug}`"
          class="group mx-auto mt-8 inline-flex min-h-11 w-fit items-center gap-2 rounded-full bg-primary px-6 py-2.5 text-sm font-semibold text-[rgb(40_45_38)] outline-none transition hover:bg-primary-muted focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-white"
        >
          {{ item.ctaLabel }}
          <span class="transition group-hover:translate-x-0.5" aria-hidden="true">→</span>
        </NuxtLink>

        <p class="mt-6 max-w-prose border-t border-edge/60 pt-5 text-center text-[12px] leading-relaxed text-ink-muted">
          花语与文化联想非植物学科普定论；正文与数据来源以百科条目为准。
        </p>
      </div>
    </div>
  </section>
</template>

<script setup lang="ts">
import type { HomeFeaturedChapter } from '~/types/home-featured'

const props = defineProps<{
  item: HomeFeaturedChapter
}>()

const headingId = computed(() => `home-flower-heading-${props.item.slug}`)

const scrollParallax = ref(0)

const chapterBgStyle = computed(() => ({
  backgroundImage: `url(${props.item.coverPhoto})`,
  backgroundPosition: props.item.coverFocalPoint || 'center',
}))

const proseScrollStyle = computed(() => ({
  transform: `translate3d(0, ${scrollParallax.value}px, 0)`,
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
    scrollParallax.value = 0
    return
  }

  const r = host.getBoundingClientRect()
  const vh = window.innerHeight || 1
  const sampleY = r.top + r.height * 0.36
  const u = (vh * 0.5 - sampleY) / (vh * 0.92)
  const c = Math.max(-1, Math.min(1, u))
  scrollParallax.value = -c * 10
}

function scheduleScrollParallax() {
  if (typeof window === 'undefined')
    return
  if (parallaxRaf !== 0)
    return
  parallaxRaf = window.requestAnimationFrame(updateScrollParallax)
}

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

watch(() => props.item.coverPhoto, () => {
  coverBroken.value = false
})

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

  sectionObserver.observe(el as unknown as Element)
})

onBeforeUnmount(() => {
  sectionObserver?.disconnect()
  sectionObserver = undefined
  parallaxCleanup?.()
  parallaxCleanup = undefined
})
</script>
