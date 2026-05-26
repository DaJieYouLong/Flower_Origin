/** 与 backend SourceItem / articles.sources JSONB 对齐 */

export type ArticleSource = {
  source_url: string
  license: string
  scraped_at?: string | null
  verified_by_admin?: boolean
  source_id?: string | null
  display_name?: string | null
}

export function formatSourceLabel(source: ArticleSource): string {
  if (source.display_name?.trim())
    return source.display_name.trim()
  try {
    return new URL(source.source_url).hostname
  }
  catch {
    return source.source_url
  }
}

export function formatScrapedAt(iso: string | null | undefined): string | null {
  if (!iso?.trim())
    return null
  const date = new Date(iso)
  if (Number.isNaN(date.getTime()))
    return iso
  return date.toLocaleDateString('zh-CN', { timeZone: 'UTC' })
}

export function sourcesHasContent(sources: ArticleSource[] | null | undefined): boolean {
  return Array.isArray(sources) && sources.length > 0
}
