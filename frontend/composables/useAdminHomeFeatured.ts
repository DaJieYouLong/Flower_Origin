import type {
  HomeFeaturedPublicResponse,
  HomeFeaturedSlotAdmin,
  HomeFeaturedSlotUpsert,
} from '~/types/home-featured'

type AdminListResponse = { items: HomeFeaturedSlotAdmin[] }

export function useAdminHomeFeatured() {
  const api = useApiFetch()

  async function fetchSlots() {
    return api<AdminListResponse>('/api/v1/admin/home/featured')
  }

  async function saveSlots(slots: HomeFeaturedSlotUpsert[]) {
    return api<AdminListResponse>('/api/v1/admin/home/featured', {
      method: 'PUT',
      body: { slots },
    })
  }

  async function previewSlots(slots: HomeFeaturedSlotUpsert[]) {
    return api<HomeFeaturedPublicResponse>('/api/v1/admin/home/featured/preview', {
      method: 'POST',
      body: { slots },
    })
  }

  async function uploadHomeCover(file: File) {
    const form = new FormData()
    form.append('file', file)
    form.append('context', 'home')
    return api<{ object_key: string, public_url: string }>('/api/v1/media/upload', {
      method: 'POST',
      body: form,
    })
  }

  return {
    fetchSlots,
    saveSlots,
    previewSlots,
    uploadHomeCover,
  }
}
