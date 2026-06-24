type PaginatedArticles = {
  items: Array<{ slug: string; updated_at: string }>
  page: number
  total_pages: number
}

function stripTrailingSlash(value: string) {
  return value.replace(/\/$/, '')
}

function escapeXml(value: string) {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll('\'', '&apos;')
}

export async function fetchPublishedArticleUrls(apiBase: string, siteUrl: string) {
  const base = stripTrailingSlash(apiBase)
  const origin = stripTrailingSlash(siteUrl)
  const entries: Array<{ loc: string; lastmod?: string }> = []

  let page = 1
  while (page <= 100) {
    const data = await $fetch<PaginatedArticles>(`${base}/api/v1/browse/articles`, {
      query: { page, page_size: 100 },
    })
    for (const item of data.items) {
      entries.push({
        loc: `${origin}/p/${item.slug}`,
        lastmod: item.updated_at.slice(0, 10),
      })
    }
    if (page >= data.total_pages || data.total_pages === 0)
      break
    page += 1
  }

  return entries
}

export function buildSitemapXml(entries: Array<{ loc: string; lastmod?: string }>) {
  const body = entries
    .map((entry) => {
      const lastmod = entry.lastmod ? `\n    <lastmod>${escapeXml(entry.lastmod)}</lastmod>` : ''
      return `  <url>\n    <loc>${escapeXml(entry.loc)}</loc>${lastmod}\n  </url>`
    })
    .join('\n')

  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${body}\n</urlset>\n`
}
