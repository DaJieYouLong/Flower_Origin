<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">注册</h1>
    <form class="flex flex-col gap-4 rounded-xl bg-surface-elevated px-8 py-8 ring-1 ring-edge shadow-sm">
      <p class="text-sm leading-relaxed text-ink-muted">占位：稍后对接注册流与邮箱验证路由。</p>
      <button type="button" class="rounded-xl border border-edge py-3 font-semibold text-ink hover:border-primary hover:text-primary" @click="$router.back()">
        返回
      </button>
      <div class="text-center text-sm text-ink-muted">
        已有帐号？
        <NuxtLink class="underline hover:text-primary" to="/login">去登录</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ middleware: 'guest' })

useSiteSeo({
  title: '注册',
  description: '注册花卉百科用户。',
})
</script>
