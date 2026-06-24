<template>
  <div class="relative flex min-h-screen flex-col">
    <SiteHeader />
    <div class="relative z-[1] flex-1 px-3 py-10 sm:px-5 lg:px-7">
      <div class="mx-auto flex w-full max-w-screen-2xl flex-col gap-8 md:flex-row">
        <MeSidebar />
        <main class="min-w-0 flex-1">
          <slot />
        </main>
      </div>
    </div>
    <SiteFooter />
  </div>
</template>

<script setup lang="ts">
useHead({
  meta: [{ name: 'robots', content: 'noindex, nofollow' }],
})
</script>
