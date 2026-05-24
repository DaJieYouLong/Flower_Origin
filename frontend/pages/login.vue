<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">登录</h1>
    <p v-if="sessionReason" class="rounded-lg bg-accent-warm/15 px-3 py-2 text-sm text-ink">
      登录会话已失效，请重新登录。
    </p>
    <!-- 占位：接入 OpenAPI 登录与 CSRF/H captcha -->
    <form class="flex flex-col gap-4 rounded-xl bg-surface-elevated px-8 py-8 ring-1 ring-edge shadow-sm">
      <div class="flex flex-col gap-1 text-sm font-medium">
        <label class="block text-xs font-semibold text-ink">邮箱占位</label>
        <input
          aria-disabled="true"
          tabindex="-1"
          placeholder="稍后接后端"
          disabled
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink-muted"
        >
      </div>
      <div class="flex flex-col gap-1">
        <label class="block text-xs font-semibold text-ink text-sm">密码占位</label>
        <input
          aria-disabled="true"
          tabindex="-1"
          disabled
          type="password"
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink-muted"
        >
      </div>
      <button type="button" class="rounded-xl bg-primary py-3 font-semibold text-[rgb(40_45_38)] hover:opacity-90" @click="mockSignIn">
        占位：写入假登录态以便验证 /me
      </button>
      <div class="text-center text-sm text-ink-muted">
        <NuxtLink class="underline decoration-dotted underline-offset-4 hover:text-primary" to="/register">尚无帐户？注册</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { normalizeRedirect } from '~/utils/safe-redirect'

definePageMeta({ middleware: 'guest' })

const route = useRoute()
const user = useAuthUser()

const redirectTarget = computed(() => normalizeRedirect(route.query.redirect as string | undefined))
const sessionReason = computed(() => route.query.reason === 'session')

useSiteSeo({
  title: '登录',
  description: '登录花卉百科个人账户。',
})

function mockSignIn() {
  user.value = { id: 'dev', displayName: '本地调试用户' }
  navigateTo(redirectTarget.value ?? '/me/account')
}
</script>
