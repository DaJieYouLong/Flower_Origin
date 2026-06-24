<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">登录</h1>
    <p v-if="sessionReason" class="rounded-lg bg-accent-warm/15 px-3 py-2 text-sm text-ink">
      登录会话已失效，请重新登录。
    </p>
    <form
      class="flex flex-col gap-4 rounded-xl bg-surface-elevated px-8 py-8 shadow-sm ring-1 ring-edge"
      @submit.prevent="onSubmit"
    >
      <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
        {{ errorMessage }}
      </p>
      <div class="flex flex-col gap-1 text-sm font-medium">
        <label class="block text-xs font-semibold text-ink" for="login-email">邮箱</label>
        <input
          id="login-email"
          v-model.trim="email"
          type="email"
          autocomplete="email"
          required
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>
      <div class="flex flex-col gap-1">
        <label class="block text-xs font-semibold text-ink" for="login-password">密码</label>
        <input
          id="login-password"
          v-model="password"
          type="password"
          autocomplete="current-password"
          required
          minlength="8"
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>
      <button
        type="submit"
        class="ui-btn-primary w-full"
        :disabled="submitting"
      >
        {{ submitting ? '登录中…' : '登录' }}
      </button>
      <div class="flex flex-col gap-2 text-center text-sm text-ink-muted">
        <NuxtLink class="underline decoration-dotted underline-offset-4 hover:text-primary" to="/forgot-password">
          忘记密码？
        </NuxtLink>
        <NuxtLink class="underline decoration-dotted underline-offset-4 hover:text-primary" to="/register">
          尚无帐户？注册
        </NuxtLink>
        <NuxtLink class="underline decoration-dotted underline-offset-4 hover:text-primary" to="/legal/terms">
          用户协议
        </NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ middleware: 'guest', layout: 'auth' })

const route = useRoute()
const { login, redirectAfterAuth } = useAuth()

const email = ref('')
const password = ref('')
const submitting = ref(false)
const errorMessage = ref('')

const sessionReason = computed(() => route.query.reason === 'session')

useSiteSeo({
  title: '登录',
  description: '登录花卉百科个人账户。',
})

async function onSubmit() {
  errorMessage.value = ''
  submitting.value = true
  try {
    await login({ email: email.value, password: password.value })
    await navigateTo(redirectAfterAuth('/me/account'))
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '邮箱或密码不正确')
  }
  finally {
    submitting.value = false
  }
}
</script>
