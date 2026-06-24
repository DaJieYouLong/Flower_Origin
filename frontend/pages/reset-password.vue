<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">重置密码</h1>

    <div v-if="!token" class="rounded-xl bg-danger/10 px-6 py-5 text-sm text-danger ring-1 ring-danger/20">
      缺少重置令牌，请从邮件中的链接进入本页。
      <NuxtLink class="mt-3 block font-medium text-primary underline" to="/forgot-password">
        重新申请重置
      </NuxtLink>
    </div>

    <div
      v-else-if="success"
      class="space-y-4 rounded-xl bg-primary-muted/30 px-6 py-5 text-sm leading-relaxed text-ink ring-1 ring-edge"
    >
      <p class="font-medium">密码已更新，请使用新密码登录。</p>
      <NuxtLink class="inline-block font-medium text-primary underline" to="/login">
        去登录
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
        <label class="block text-xs font-semibold text-ink" for="reset-password">新密码</label>
        <input
          id="reset-password"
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
        <label class="block text-xs font-semibold text-ink" for="reset-password2">确认新密码</label>
        <input
          id="reset-password2"
          v-model="password2"
          type="password"
          autocomplete="new-password"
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
        {{ submitting ? '保存中…' : '保存新密码' }}
      </button>
    </form>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ middleware: 'guest', layout: 'default' })

const route = useRoute()
const { resetPassword } = useAuth()

const password = ref('')
const password2 = ref('')
const submitting = ref(false)
const success = ref(false)
const errorMessage = ref('')

const token = computed(() =>
  typeof route.query.token === 'string' ? route.query.token.trim() : '',
)

useSiteSeo({
  title: '重置密码',
  robots: 'noindex, nofollow',
})

async function onSubmit() {
  errorMessage.value = ''
  if (password.value !== password2.value) {
    errorMessage.value = '两次输入的密码不一致'
    return
  }
  submitting.value = true
  try {
    await resetPassword(token.value, password.value)
    success.value = true
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '重置链接无效或已过期')
  }
  finally {
    submitting.value = false
  }
}
</script>
