import type { NotePublic, PaginatedNotes } from '~/constants/personalization-api'

export function useNotes() {
  const api = useApiFetch()

  function listNotes(page = 1, pageSize = 20) {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    })
    return api<PaginatedNotes>(`/api/v1/me/notes?${params.toString()}`)
  }

  function getNoteByArticle(articleId: string) {
    return api<NotePublic>(`/api/v1/me/notes/by-article/${encodeURIComponent(articleId)}`)
  }

  function saveNoteByArticle(articleId: string, content: string) {
    return api<NotePublic>(`/api/v1/me/notes/by-article/${encodeURIComponent(articleId)}`, {
      method: 'PUT',
      body: { content },
    })
  }

  function deleteNoteByArticle(articleId: string) {
    return api(`/api/v1/me/notes/by-article/${encodeURIComponent(articleId)}`, {
      method: 'DELETE',
    })
  }

  return {
    listNotes,
    getNoteByArticle,
    saveNoteByArticle,
    deleteNoteByArticle,
  }
}
