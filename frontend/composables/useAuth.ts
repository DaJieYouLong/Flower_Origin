import type { FetchError } from 'ofetch'
import type { ApiErrorBody, UserPublic } from '~/types/api'
import { normalizeRedirect } from '~/utils/safe-redirect'

type LoginPayload = { email: string; password: string }
type RegisterPayload = { email: string; password: string }

let authInflight: Promise<void> | null = null

export function useAuth() {
  const user = useAuthUser()
  const authReady = useAuthReady()
  const api = useApiFetch()

  async function fetchMe(): Promise<UserPublic | null> {
    try {
      const me = await api<UserPublic>('/api/v1/me')
      user.value = me
      return me
    }
    catch (err) {
      const status = (err as FetchError<ApiErrorBody>)?.statusCode ?? (err as FetchError)?.status
      if (status === 401) {
        user.value = null
        return null
      }
      throw err
    }
  }

  async function ensureAuth(): Promise<void> {
    if (authReady.value) return
    if (!authInflight) {
      authInflight = (async () => {
        try {
          await fetchMe()
        }
        catch {
          user.value = null
        }
        finally {
          authReady.value = true
          authInflight = null
        }
      })()
    }
    await authInflight
  }

  async function login(payload: LoginPayload): Promise<UserPublic> {
    const me = await api<UserPublic>('/api/v1/auth/login', {
      method: 'POST',
      body: payload,
    })
    user.value = me
    authReady.value = true
    return me
  }

  async function register(payload: RegisterPayload): Promise<UserPublic> {
    const me = await api<UserPublic>('/api/v1/auth/register', {
      method: 'POST',
      body: payload,
    })
    user.value = me
    authReady.value = true
    return me
  }

  async function logout(): Promise<void> {
    try {
      await api('/api/v1/auth/logout', { method: 'POST' })
    }
    finally {
      user.value = null
    }
  }

  async function verifyEmail(token: string): Promise<void> {
    await api('/api/v1/auth/verify-email', {
      method: 'POST',
      body: { token },
    })
    await fetchMe()
  }

  function handleSessionExpired(): void {
    user.value = null
    if (!import.meta.client) return
    const route = useRoute()
    const path = route.fullPath
    if (path.startsWith('/login') || path.startsWith('/register')) return
    if (!path.startsWith('/me') && !path.startsWith('/admin')) return
    navigateTo(`/login?reason=session&redirect=${encodeURIComponent(path)}`)
  }

  function redirectAfterAuth(fallback = '/me/account'): string {
    const route = useRoute()
    return normalizeRedirect(route.query.redirect as string | undefined) ?? fallback
  }

  return {
    user,
    authReady,
    fetchMe,
    ensureAuth,
    login,
    register,
    logout,
    verifyEmail,
    handleSessionExpired,
    redirectAfterAuth,
  }
}
