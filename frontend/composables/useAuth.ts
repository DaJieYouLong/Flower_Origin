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
      const response = await api.raw<UserPublic>('/api/v1/me')
      if (response.status === 401) {
        user.value = null
        return null
      }
      if (!response.ok) {
        throw new Error(`fetch_me_failed:${response.status}`)
      }
      user.value = response._data
      return response._data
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

  async function requestPasswordReset(email: string): Promise<void> {
    await api('/api/v1/auth/forgot-password', {
      method: 'POST',
      body: { email },
    })
  }

  async function resetPassword(token: string, newPassword: string): Promise<void> {
    await api('/api/v1/auth/reset-password', {
      method: 'POST',
      body: { token, new_password: newPassword },
    })
  }

  async function changePassword(oldPassword: string, newPassword: string): Promise<void> {
    await api('/api/v1/me/password', {
      method: 'POST',
      body: { old_password: oldPassword, new_password: newPassword },
    })
    await fetchMe()
  }

  async function deleteAccount(password: string): Promise<void> {
    await api('/api/v1/me', {
      method: 'DELETE',
      body: { password, confirm: true },
    })
    user.value = null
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
    requestPasswordReset,
    resetPassword,
    changePassword,
    deleteAccount,
    handleSessionExpired,
    redirectAfterAuth,
  }
}
