<template>
  <div class="relative flex min-h-dvh flex-col">
    <SiteHeader />
    <main
      class="relative z-[1] flex flex-1 flex-col"
      :class="
        isHomeRoute
          ? 'px-0 pb-10 pt-0'
          : 'px-3 py-10 sm:px-5 lg:px-7'
      "
    >
      <div class="mx-auto flex w-full max-w-screen-2xl flex-1 flex-col">
        <slot />
      </div>
    </main>
    <SiteFooter />
    <CatalogCompareFloatingBar />
  </div>
</template>

<script setup lang="ts">
const route = useRoute()
/** 首页全宽背景铺满视口，main 不再加水平 padding（由各屏自行 control 文案边距） */
const isHomeRoute = computed(() => route.path === '/')
</script>
