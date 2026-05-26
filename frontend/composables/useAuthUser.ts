import type { UserPublic } from '~/types/api'

export function useAuthUser() {
  return useState<UserPublic | null>('auth:user', () => null)
}

export function useAuthReady() {
  return useState<boolean>('auth:ready', () => false)
}

export function userDisplayLabel(user: UserPublic): string {
  return user.display_name?.trim() || user.email.split('@')[0] || user.email
}
