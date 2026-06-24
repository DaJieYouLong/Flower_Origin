<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">忘记密码</h1>
    <p class="text-sm leading-relaxed text-ink-muted">
      输入注册邮箱，我们将发送重置链接（开发环境请在后端控制台日志中查看链接）。
    </p>

    <div
      v-if="submitted"
      class="space-y-4 rounded-xl bg-primary-muted/30 px-6 py-5 text-sm leading-relaxed text-ink ring-1 ring-edge"
    >
      <p class="font-medium">若该邮箱已注册，重置邮件已发送。</p>
      <p class="text-ink-muted">
        请查收邮件并点击链接，在重置页设置新密码。链接约 1 小时内有效。
      </p>
      <NuxtLink class="inline-block font-medium text-primary underline" to="/login">
        返回登录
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
        <label class="block text-xs font-semibold text-ink" for="forgot-email">邮箱</label>
        <input
          id="forgot-email"
          v-model.trim="email"
          type="email"
          autocomplete="email"
          required
          class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
        >
      </div>
      <button
        type="submit"
        class="ui-btn-primary w-full"
        :disabled="submitting"
      >
        {{ submitting ? '发送中…' : '发送重置链接' }}
      </button>
      <div class="text-center text-sm text-ink-muted">
        <NuxtLink class="underline decoration-dotted underline-offset-4 hover:text-primary" to="/login">
          返回登录
        </NuxtLink>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ middleware: 'guest', layout: 'default' })

const { requestPasswordReset } = useAuth()

const email = ref('')
const submitting = ref(false)
const submitted = ref(false)
const errorMessage = ref('')

useSiteSeo({
  title: '忘记密码',
  description: '通过邮箱重置花卉百科账户密码。',
  robots: 'noindex, nofollow',
})

async function onSubmit() {
  errorMessage.value = ''
  submitting.value = true
  try {
    await requestPasswordReset(email.value)
    submitted.value = true
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '发送失败，请稍后重试')
  }
  finally {
    submitting.value = false
  }
}
</script>
