<script setup lang="ts">
/** docs §10 — 兜底错误占位 */
interface ErrorUi {
  statusCode?: number
  statusMessage?: string
}

const props = defineProps<{ error?: ErrorUi }>()
const headline = computed(() => props.error?.statusMessage ?? '出现了一个错误')

function backHome() {
  clearError({ redirect: '/' })
}
</script>

<template>
  <main class="mx-auto flex max-w-xl flex-col items-center gap-4 px-8 py-20 text-center text-ink">
    <div class="text-5xl font-black text-primary/80">{{ error?.statusCode ?? '!' }}</div>
    <h1 class="text-2xl font-semibold">{{ headline }}</h1>
    <p class="text-sm leading-relaxed text-ink-muted">若为 404/500，请参考 docs §10 与用户友好措辞。</p>
    <button
      type="button"
      class="mt-6 rounded-xl bg-primary px-6 py-3 text-sm font-semibold text-[rgb(40_45_38)]"
      @click="backHome"
    >
      返回首页
    </button>
  </main>
</template>
