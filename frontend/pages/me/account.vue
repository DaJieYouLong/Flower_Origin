<template>
  <div class="space-y-6">
    <h1 class="text-3xl font-semibold text-ink">帐户与安全</h1>

    <div v-if="!user" class="text-sm text-ink-muted">加载中…</div>

    <div v-else class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge">
      <dl class="grid gap-3 text-sm">
        <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
          <dt class="text-ink-muted">邮箱</dt>
          <dd class="text-ink">{{ user.email }}</dd>
        </div>
        <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
          <dt class="text-ink-muted">邮箱验证</dt>
          <dd class="text-ink">{{ user.email_verified ? '已验证' : '未验证' }}</dd>
        </div>
        <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
          <dt class="text-ink-muted">角色</dt>
          <dd class="text-ink">{{ user.role === 'admin' ? '管理员' : '普通用户' }}</dd>
        </div>
        <div class="grid gap-1 sm:grid-cols-[120px_1fr]">
          <dt class="text-ink-muted">注册时间</dt>
          <dd class="text-ink">{{ formattedCreatedAt }}</dd>
        </div>
      </dl>

      <p v-if="!user.email_verified" class="text-sm text-ink-muted">
        验证邮件链接格式：
        <code class="rounded bg-primary-muted/25 px-1">/auth/verify-email?token=…</code>
        （开发环境请查看后端控制台日志）
      </p>

      <button
        type="button"
        class="rounded-lg border border-edge px-4 py-2 text-sm font-medium text-ink hover:border-primary hover:text-primary"
        :disabled="loggingOut"
        @click="onLogout"
      >
        {{ loggingOut ? '退出中…' : '退出登录' }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
definePageMeta({ layout: 'me', middleware: 'auth' })

const user = useAuthUser()
const { logout } = useAuth()
const loggingOut = ref(false)

useSiteSeo({
  title: '帐户与安全',
  robots: 'noindex, nofollow',
})

const formattedCreatedAt = computed(() => {
  if (!user.value?.created_at) return '—'
  return new Date(user.value.created_at).toLocaleString('zh-CN', { timeZone: 'UTC' })
})

async function onLogout() {
  loggingOut.value = true
  try {
    await logout()
    await navigateTo('/')
  }
  finally {
    loggingOut.value = false
  }
}
</script>
