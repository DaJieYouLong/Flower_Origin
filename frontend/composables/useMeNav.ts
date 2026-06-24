import { meNavItemsForUser, type MeNavItem } from '~/constants/me-nav'

export function useMeNavLinks() {
  const user = useAuthUser()

  const links = computed((): MeNavItem[] =>
    meNavItemsForUser(user.value?.role),
  )

  return { links }
}
