<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">注册</h1>

    <div
      v-if="registered"
      class="rounded-xl bg-primary-muted/30 px-6 py-5 text-sm leading-relaxed text-ink ring-1 ring-edge"
    >
      <p class="font-medium">注册成功。</p>
      <p class="mt-2 text-ink-muted">
        我们已向你的邮箱发送验证链接（开发环境请在后端控制台日志中查看）。验证完成后即可提交条目贡献。
      </p>
      <NuxtLink class="mt-4 inline-block font-medium text-primary underline" to="/me/account">
        进入帐户中心
      </NuxtLink>
    </div>

    <form
      v-else
      class="flex flex-col gap-4 rounded-xl bg-surface-elevated px-8 py-8 shadow-sm ring-1 ring-edge"
      @submit.prevent="onSubmit"
    >
      <p v-if="errorMessage" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
        {{ errorMessage }}
      </p>
      <div class="flex flex-col gap-1">
        <label class="block text-xs font-semibold text-ink" for="register-email">邮箱</label>
        <input
          id="register-email"
          v-model.trim="email"
          type="email"
          autocomplete="email"
          required
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>
      <div class="flex flex-col gap-1">
        <label class="block text-xs font-semibold text-ink" for="register-password">密码</label>
        <input
          id="register-password"
          v-model="password"
          type="password"
          autocomplete="new-password"
          required
          minlength="8"
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
        <p class="text-xs text-ink-muted">至少 8 个字符</p>
      </div>
      <div class="flex flex-col gap-1">
        <label class="block text-xs font-semibold text-ink" for="register-password2">确认密码</label>
        <input
          id="register-password2"
          v-model="password2"
          type="password"
          autocomplete="new-password"
          required
          minlength="8"
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>
      <p class="text-xs leading-relaxed text-ink-muted">
        注册即表示你已阅读并同意
        <NuxtLink class="text-primary underline" to="/legal/terms">用户协议</NuxtLink>
        与
        <NuxtLink class="text-primary underline" to="/legal/privacy">隐私政策</NuxtLink>
        。
      </p>
      <button
        type="submit"
        class="rounded-xl bg-primary py-3 font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
        :disabled="submitting"
      >
        {{ submitting ? '注册中…' : '创建帐户' }}
      </button>
      <div class="text-center text-sm text-ink-muted">
        已有帐号？
        <NuxtLink class="underline hover:text-primary" to="/login">去登录</NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ middleware: 'guest' })

const { register } = useAuth()

const email = ref('')
const password = ref('')
const password2 = ref('')
const submitting = ref(false)
const errorMessage = ref('')
const registered = ref(false)

useSiteSeo({
  title: '注册',
  description: '注册花卉百科用户。',
})

async function onSubmit() {
  errorMessage.value = ''
  if (password.value !== password2.value) {
    errorMessage.value = '两次输入的密码不一致'
    return
  }
  submitting.value = true
  try {
    await register({ email: email.value, password: password.value })
    registered.value = true
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '注册失败，请检查邮箱与密码')
  }
  finally {
    submitting.value = false
  }
}
</script>
