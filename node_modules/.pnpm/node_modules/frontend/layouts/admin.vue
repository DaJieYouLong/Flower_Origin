<template>
  <div class="relative min-h-screen bg-surface-base md:flex">
    <aside class="hidden w-56 shrink-0 border-r border-edge bg-surface-elevated p-6 md:block">
      <p class="text-sm font-semibold text-ink">管理后台</p>
      <nav class="mt-8 flex flex-col gap-2 text-sm">
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin">仪表盘</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin/articles">条目管理</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin/home">首页编排</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin/reviews">审核队列</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin/reports">举报管理</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/admin/audit">审计日志</NuxtLink>
        <NuxtLink class="rounded px-2 py-1 text-ink-muted hover:bg-primary-muted/40 hover:text-ink" to="/">← 前台</NuxtLink>
      </nav>
    </aside>
    <main class="min-h-screen flex-1 px-6 py-10">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
useHead({
  meta: [{ name: 'robots', content: 'noindex, nofollow' }],
})
</script>
