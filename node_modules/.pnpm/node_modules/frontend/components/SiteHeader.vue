<template>
  <header class="sticky top-0 z-50 border-b border-edge bg-surface-base/95 backdrop-blur">
    <!-- 单层栅格：避免 flex-wrap/order 把小屏错乱带到桌面 -->
    <div
      class="mx-auto grid max-w-screen-2xl gap-4 px-3 py-3 sm:px-5 lg:grid-cols-[auto_minmax(0,1fr)_auto] lg:items-center lg:gap-6 lg:px-7"
    >
      <div class="flex flex-wrap items-center gap-x-6 gap-y-2">
        <NuxtLink to="/" class="whitespace-nowrap font-semibold text-ink">花卉百科</NuxtLink>

        <nav class="flex flex-wrap items-center gap-x-5 text-sm lg:gap-8" aria-label="主导航">
          <NuxtLink
            v-for="item in nav"
            :key="item.to"
            :to="item.to"
            class="border-b-2 border-transparent pb-0.5 text-ink-muted transition hover:border-primary hover:text-primary"
            active-class="!border-primary !text-primary"
          >
            {{ item.label }}
          </NuxtLink>
        </nav>
      </div>

      <form
        class="col-span-full flex items-center gap-2 lg:col-span-1 lg:col-start-2 lg:max-w-3xl lg:justify-self-center lg:w-full"
        role="search"
        @submit.prevent="onSubmit"
      >
        <label class="sr-only" for="site-search">全站检索</label>
        <input
          id="site-search"
          v-model.trim="query"
          type="search"
          name="q"
          maxlength="128"
          placeholder="全站检索…（回车跳转 /search）"
          autocomplete="off"
          class="h-10 min-w-0 flex-1 rounded-lg border border-edge bg-white/90 px-3 text-sm outline-none placeholder:text-ink-muted"
        >
        <button
          type="submit"
          class="shrink-0 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-[rgb(40_45_38)] hover:opacity-90"
        >
          搜索
        </button>
      </form>

      <div class="flex items-center justify-end gap-4 justify-self-end text-sm">
        <ClientOnly>
          <template v-if="user">
            <div class="relative">
              <details class="group">
                <summary class="cursor-pointer list-none text-ink">
                  {{ displayName }}
                </summary>
                <div class="absolute right-0 z-50 mt-3 w-48 rounded-xl border border-edge bg-surface-elevated py-2 text-sm shadow-sm">
                  <NuxtLink class="block px-3 py-2 hover:bg-primary-muted/30" to="/me/account">帐户与安全</NuxtLink>
                  <NuxtLink class="block px-3 py-2 hover:bg-primary-muted/30" to="/me/favorites">我的收藏</NuxtLink>
                  <NuxtLink
                    v-if="user.role === 'admin'"
                    class="block px-3 py-2 hover:bg-primary-muted/30"
                    to="/admin"
                  >
                    管理后台
                  </NuxtLink>
                  <hr class="my-1 border-edge">
                  <button
                    type="button"
                    class="block w-full px-3 py-2 text-left hover:bg-danger/10 hover:text-danger disabled:opacity-60"
                    :disabled="signingOut"
                    @click="onSignOut"
                  >
                    {{ signingOut ? '退出中…' : '退出登录' }}
                  </button>
                </div>
              </details>
            </div>
          </template>
          <template v-else>
            <NuxtLink class="rounded-lg px-2 py-1 text-ink-muted hover:text-primary" to="/login">登录</NuxtLink>
            <NuxtLink
              class="rounded-lg border border-primary/40 px-3 py-1 font-medium text-primary hover:bg-primary-muted/60"
              to="/register"
            >
              注册
            </NuxtLink>
          </template>
          <template #fallback>
            <span class="h-10 w-[120px] animate-pulse rounded bg-edge/60" aria-hidden="true"></span>
          </template>
        </ClientOnly>
      </div>
    </div>
  </header>
</template>

<script setup lang="ts">
const nav = [
  { label: '首页', to: '/' },
  { label: '百科浏览', to: '/browse' },
  { label: '图鉴', to: '/atlas' },
] as const

const query = ref('')
const router = useRouter()
const route = useRoute()
const user = useAuthUser()
const { logout } = useAuth()
const signingOut = ref(false)

const displayName = computed(() => (user.value ? userDisplayLabel(user.value) : ''))

watch(
  () => route.fullPath,
  () => {
    if (route.path.startsWith('/search')) {
      const q = typeof route.query.q === 'string' ? route.query.q : ''
      query.value = q
    }
  },
  { immediate: true },
)

function onSubmit() {
  if (!query.value) {
    navigateTo('/search')
    return
  }
  router.push({ path: '/search', query: { q: query.value } })
}

async function onSignOut() {
  signingOut.value = true
  try {
    await logout()
    await reloadNuxtApp({ path: '/' })
  }
  finally {
    signingOut.value = false
  }
}
</script>
