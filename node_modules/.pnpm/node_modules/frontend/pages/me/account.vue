<template>
  <div class="space-y-8">
    <h1 class="text-3xl font-semibold text-ink">帐户与安全</h1>

    <div v-if="!user" class="text-sm text-ink-muted">加载中…</div>

    <template v-else>
      <section class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge">
        <h2 class="text-lg font-semibold text-ink">基本信息</h2>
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
      </section>

      <section class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge">
        <h2 class="text-lg font-semibold text-ink">本地适生</h2>
        <p class="text-sm leading-relaxed text-ink-muted">
          选择你所在的省/直辖市，浏览与条目页将显示适生提示（较适合 / 需注意 / 数据不足）。
        </p>
        <CatalogRegionPicker />
      </section>

      <section class="space-y-4 rounded-xl bg-surface-elevated p-6 ring-1 ring-edge">
        <h2 class="text-lg font-semibold text-ink">修改密码</h2>
        <form class="flex max-w-md flex-col gap-4" @submit.prevent="onChangePassword">
          <p v-if="passwordMessage" class="rounded-lg px-3 py-2 text-sm" :class="passwordError ? 'bg-danger/10 text-danger' : 'bg-primary-muted/30 text-ink'" role="status">
            {{ passwordMessage }}
          </p>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="old-password">当前密码</label>
            <input
              id="old-password"
              v-model="oldPassword"
              type="password"
              autocomplete="current-password"
              required
              class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <div class="flex flex-col gap-1">
            <label class="text-xs font-semibold text-ink" for="new-password">新密码</label>
            <input
              id="new-password"
              v-model="newPassword"
              type="password"
              autocomplete="new-password"
              required
              minlength="8"
              class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
            >
          </div>
          <button
            type="submit"
            class="self-start rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-[rgb(40_45_38)] hover:opacity-90 disabled:opacity-60"
            :disabled="changingPassword"
          >
            {{ changingPassword ? '保存中…' : '更新密码' }}
          </button>
        </form>
      </section>

      <section v-if="user.role !== 'admin'" class="space-y-4 rounded-xl border border-danger/25 bg-danger/5 p-6 ring-1 ring-danger/15">
        <h2 class="text-lg font-semibold text-ink">注销帐户</h2>
        <p class="text-sm leading-relaxed text-ink-muted">
          注销后无法恢复。你的收藏、笔记将被删除；已通过审核的贡献将保留内容但不再显示提交者信息。
        </p>
        <button
          type="button"
          class="rounded-lg border border-danger/40 px-4 py-2 text-sm font-medium text-danger hover:bg-danger/10"
          @click="deleteModalOpen = true"
        >
          注销我的帐户
        </button>
      </section>

      <p v-else class="rounded-xl border border-dashed border-edge bg-surface-base/80 px-5 py-4 text-sm text-ink-muted">
        管理员帐户不可自助注销，请联系系统维护者。
      </p>
    </template>

    <Teleport to="body">
      <div
        v-if="deleteModalOpen"
        class="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
        role="dialog"
        aria-modal="true"
        aria-labelledby="delete-account-title"
        @click.self="closeDeleteModal"
      >
        <div class="w-full max-w-md rounded-2xl bg-surface-elevated p-6 shadow-lg ring-1 ring-edge">
          <h2 id="delete-account-title" class="text-lg font-semibold text-ink">确认注销帐户</h2>
          <p class="mt-2 text-sm text-ink-muted">
            此操作不可撤销。请输入当前密码并勾选确认。
          </p>
          <form class="mt-5 space-y-4" @submit.prevent="onDeleteAccount">
            <p v-if="deleteError" class="rounded-lg bg-danger/10 px-3 py-2 text-sm text-danger" role="alert">
              {{ deleteError }}
            </p>
            <div class="flex flex-col gap-1">
              <label class="text-xs font-semibold text-ink" for="delete-password">当前密码</label>
              <input
                id="delete-password"
                v-model="deletePassword"
                type="password"
                autocomplete="current-password"
                required
                class="h-11 rounded-xl border border-edge bg-white/85 px-3 text-[15px] text-ink outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
            </div>
            <label class="flex items-start gap-2 text-sm text-ink">
              <input v-model="deleteConfirm" type="checkbox" class="mt-1">
              <span>我了解数据将被永久删除，且此操作无法撤销。</span>
            </label>
            <div class="flex flex-wrap justify-end gap-2 pt-2">
              <button
                type="button"
                class="rounded-lg border border-edge px-4 py-2 text-sm font-medium text-ink hover:border-primary"
                :disabled="deleting"
                @click="closeDeleteModal"
              >
                取消
              </button>
              <button
                type="submit"
                class="rounded-lg bg-danger px-4 py-2 text-sm font-semibold text-white hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60"
                :disabled="deleting || !deleteConfirm"
              >
                {{ deleting ? '注销中…' : '确认注销' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup lang="ts">
import { getApiErrorMessage } from '~/utils/api-error'

definePageMeta({ layout: 'me', middleware: 'auth' })

const user = useAuthUser()
const { logout, changePassword, deleteAccount } = useAuth()
const loggingOut = ref(false)
const changingPassword = ref(false)
const oldPassword = ref('')
const newPassword = ref('')
const passwordMessage = ref('')
const passwordError = ref(false)

const deleteModalOpen = ref(false)
const deletePassword = ref('')
const deleteConfirm = ref(false)
const deleting = ref(false)
const deleteError = ref('')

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

async function onChangePassword() {
  passwordMessage.value = ''
  passwordError.value = false
  changingPassword.value = true
  try {
    await changePassword(oldPassword.value, newPassword.value)
    oldPassword.value = ''
    newPassword.value = ''
    passwordMessage.value = '密码已更新。'
  }
  catch (err) {
    passwordError.value = true
    passwordMessage.value = getApiErrorMessage(err, '修改失败，请检查当前密码')
  }
  finally {
    changingPassword.value = false
  }
}

function closeDeleteModal() {
  if (deleting.value) return
  deleteModalOpen.value = false
  deletePassword.value = ''
  deleteConfirm.value = false
  deleteError.value = ''
}

async function onDeleteAccount() {
  if (!deleteConfirm.value) return
  deleteError.value = ''
  deleting.value = true
  try {
    await deleteAccount(deletePassword.value)
    await navigateTo('/')
  }
  catch (err) {
    deleteError.value = getApiErrorMessage(err, '注销失败，请检查密码')
  }
  finally {
    deleting.value = false
  }
}
</script>
