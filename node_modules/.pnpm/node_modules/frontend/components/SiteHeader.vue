<template>
  <header class="sticky top-0 z-50 border-b border-edge bg-surface-base/95 backdrop-blur">
    <!-- 三层结构：Logo+导航 | 搜索 | 用户操作 -->
    <div class="mx-auto flex max-w-screen-2xl flex-col gap-3 px-3 py-3 sm:px-5 lg:flex-row lg:items-center lg:justify-between lg:gap-6 lg:px-7">
      <!-- 左侧：Logo + 导航 -->
      <div class="flex items-center justify-between gap-6">
        <div class="flex items-center gap-6">
          <NuxtLink to="/" class="shrink-0 whitespace-nowrap font-semibold text-ink">花卉百科</NuxtLink>

          <!-- 桌面端导航 -->
          <nav class="hidden items-center gap-6 text-sm md:flex" aria-label="主导航">
            <NuxtLink
              v-for="item in nav"
              :key="item.to"
              :to="item.to"
              class="border-b-2 border-transparent py-1 text-ink-muted transition-colors hover:text-primary"
              active-class="border-primary text-primary"
            >
              {{ item.label }}
            </NuxtLink>
          </nav>
        </div>

        <!-- 移动端：汉堡菜单 -->
        <details class="md:hidden" ref="mobileMenuRef">
          <summary class="flex cursor-pointer items-center gap-1 rounded-lg p-2 text-ink-muted hover:bg-surface-elevated hover:text-ink">
            <span class="sr-only">菜单</span>
            <svg class="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </summary>
          <div class="absolute right-3 top-14 z-50 w-48 rounded-xl border border-edge bg-surface-elevated py-2 text-sm shadow-lg">
            <NuxtLink
              v-for="item in nav"
              :key="item.to"
              :to="item.to"
              class="block px-4 py-2 hover:bg-primary-muted/30"
              active-class="text-primary"
              @click="closeMobileMenu"
            >
              {{ item.label }}
            </NuxtLink>
          </div>
        </details>
      </div>

      <!-- 中部：搜索框 -->
      <form
        class="flex flex-1 items-center gap-2 lg:max-w-xl lg:mx-4"
        role="search"
        @submit.prevent="onSubmit"
      >
        <label class="sr-only" for="site-search">全站检索</label>
        <div class="relative flex-1">
          <input
            id="site-search"
            v-model.trim="query"
            type="search"
            name="q"
            maxlength="128"
            placeholder="搜索花卉、百科…"
            autocomplete="off"
            class="h-10 w-full rounded-lg border border-edge bg-white/90 pl-9 pr-3 text-sm text-ink outline-none placeholder:text-ink-muted focus-visible:ring-2 focus-visible:ring-primary"
          >
          <!-- 搜索图标 -->
          <svg class="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>
        <button
          type="submit"
          class="ui-btn-primary ui-btn-sm shrink-0"
        >
          搜索
        </button>
      </form>

      <!-- 右侧：用户操作 -->
      <div class="flex items-center justify-end gap-3 text-sm">
        <ClientOnly>
          <CatalogRegionPicker />
        </ClientOnly>
        <ClientOnly>
          <template v-if="user">
            <div class="relative">
              <details class="group">
                <summary class="flex cursor-pointer list-none items-center gap-1 rounded-lg p-2 text-ink hover:bg-surface-elevated">
                  <span class="max-w-[80px] truncate sm:max-w-[120px]">{{ displayName }}</span>
                  <svg class="h-4 w-4 text-ink-muted" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                  </svg>
                </summary>
                <div class="absolute right-0 z-50 mt-2 w-48 rounded-xl border border-edge bg-surface-elevated py-2 text-sm shadow-lg">
                  <NuxtLink
                    v-for="item in meNavLinks"
                    :key="item.to"
                    class="block px-4 py-2 hover:bg-primary-muted/30"
                    :to="item.to"
                  >
                    {{ item.label }}
                  </NuxtLink>
                  <hr class="my-1 border-edge">
                  <button
                    type="button"
                    class="block w-full px-4 py-2 text-left hover:bg-danger/10 hover:text-danger disabled:opacity-60"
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
            <NuxtLink class="ui-btn-ghost ui-btn-sm px-2" to="/login">登录</NuxtLink>
            <NuxtLink
              class="ui-btn-secondary ui-btn-sm"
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
import { MAIN_NAV_ITEMS } from '~/constants/main-nav'

const nav = MAIN_NAV_ITEMS

const query = ref('')
const router = useRouter()
const route = useRoute()
const user = useAuthUser()
const { links: meNavLinks } = useMeNavLinks()
const { logout } = useAuth()
const signingOut = ref(false)
const mobileMenuRef = ref<HTMLDetailsElement | null>(null)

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

function closeMobileMenu() {
  if (mobileMenuRef.value) {
    mobileMenuRef.value.open = false
  }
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
