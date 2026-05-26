import type { ArticleSummary } from '~/constants/browse-api'

export type FavoriteItem = {
  favorited_at: string
  article: ArticleSummary
}

export type PaginatedFavorites = {
  items: FavoriteItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type NotePublic = {
  article_id: string
  content: string
  created_at: string
  updated_at: string
}

export type NoteListItem = {
  article_id: string
  slug: string
  title_zh: string
  content: string
  updated_at: string
}

export type PaginatedNotes = {
  items: NoteListItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}
