import type { PaginatedFavorites } from '~/constants/personalization-api'

export function useFavorites() {
  const api = useApiFetch()

  function listFavorites(page = 1, pageSize = 20) {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    })
    return api<PaginatedFavorites>(`/api/v1/me/favorites?${params.toString()}`)
  }

  function addFavorite(articleId: string) {
    return api(`/api/v1/me/favorites`, {
      method: 'POST',
      body: { article_id: articleId },
    })
  }

  function removeFavorite(articleId: string) {
    return api(`/api/v1/me/favorites/${encodeURIComponent(articleId)}`, {
      method: 'DELETE',
    })
  }

  return {
    listFavorites,
    addFavorite,
    removeFavorite,
  }
}

export function useArticleFavorite(articleId: MaybeRefOrGetter<string | undefined>) {
  const { user, authReady } = useAuth()
  const { listFavorites, addFavorite, removeFavorite } = useFavorites()
  const idValue = computed(() => toValue(articleId))
  const isFavorited = ref(false)
  const favoriteBusy = ref(false)

  async function refreshFavoriteState() {
    if (!user.value || !idValue.value) {
      isFavorited.value = false
      return
    }
    try {
      const res = await listFavorites(1, 100)
      isFavorited.value = res.items.some((item) => item.article.id === idValue.value)
    }
    catch {
      isFavorited.value = false
    }
  }

  watch([user, idValue, authReady], () => {
    if (!authReady.value)
      return
    void refreshFavoriteState()
  }, { immediate: true })

  async function toggleFavorite() {
    if (!idValue.value || favoriteBusy.value)
      return
    favoriteBusy.value = true
    try {
      if (isFavorited.value) {
        await removeFavorite(idValue.value)
        isFavorited.value = false
      }
      else {
        await addFavorite(idValue.value)
        isFavorited.value = true
      }
    }
    finally {
      favoriteBusy.value = false
    }
  }

  return {
    isFavorited,
    favoriteBusy,
    toggleFavorite,
    refreshFavoriteState,
  }
}
