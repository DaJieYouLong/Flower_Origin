<template>
  <div class="relative flex min-h-dvh flex-col">
    <SiteHeader />
    <main
      class="relative z-[1] flex min-h-0 flex-1 flex-col items-center justify-center overflow-y-auto px-4 py-6 sm:px-6 lg:px-8"
    >
      <div class="w-full max-w-md">
        <slot />
      </div>
    </main>
    <SiteFooter class="shrink-0 py-5" />
    <CatalogCompareFloatingBar />
  </div>
</template>
