<template>
  <div class="mx-auto mt-14 max-w-md space-y-6">
    <h1 class="text-3xl font-semibold text-ink">邮箱验证</h1>

    <div v-if="pendingHint" class="rounded-xl bg-surface-elevated px-6 py-5 text-sm text-ink-muted ring-1 ring-edge">
      请查收注册邮件并点击验证链接；链接会跳转到本页并自动完成验证。
    </div>

    <div v-if="loading" class="text-sm text-ink-muted">正在验证…</div>

    <div v-else-if="success" class="space-y-4 rounded-xl bg-primary-muted/30 px-6 py-5 ring-1 ring-edge">
      <p class="font-medium text-ink">邮箱已验证，可以正常使用贡献等功能。</p>
      <NuxtLink class="inline-block text-sm font-medium text-primary underline" :to="redirectTarget">
        继续
      </NuxtLink>
    </div>

    <div v-else-if="errorMessage" class="space-y-4 rounded-xl bg-danger/10 px-6 py-5 ring-1 ring-danger/20">
      <p class="text-sm text-danger">{{ errorMessage }}</p>
      <NuxtLink class="text-sm font-medium text-primary underline" to="/me/account">返回帐户中心</NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'
import { normalizeRedirect } from '~/utils/safe-redirect'

definePageMeta({ layout: 'default' })

const route = useRoute()
const { verifyEmail } = useAuth()

const loading = ref(false)
const success = ref(false)
const errorMessage = ref('')

const pendingHint = computed(() => route.query.pending === '1' && !route.query.token)
const redirectTarget = computed(
  () => normalizeRedirect(route.query.redirect as string | undefined) ?? '/me/account',
)

useSiteSeo({
  title: '邮箱验证',
  robots: 'noindex, nofollow',
})

onMounted(async () => {
  const token = typeof route.query.token === 'string' ? route.query.token : ''
  if (!token) return

  loading.value = true
  try {
    await verifyEmail(token)
    success.value = true
  }
  catch (err) {
    errorMessage.value = getApiErrorMessage(err, '验证链接无效或已过期')
  }
  finally {
    loading.value = false
  }
})
</script>
