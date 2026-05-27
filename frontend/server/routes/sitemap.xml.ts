import { buildSitemapXml, fetchPublishedArticleUrls } from '../utils/sitemap'

export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig()
  const siteUrl = String(config.public.siteUrl ?? '').replace(/\/$/, '')
  const apiBase = String(config.public.apiBase ?? '').replace(/\/$/, '')

  const staticPaths = ['/', '/browse', '/atlas', '/legal/terms', '/legal/privacy']
  const staticEntries = staticPaths.map((path) => ({ loc: `${siteUrl}${path}` }))

  let articleEntries: Array<{ loc: string; lastmod?: string }> = []
  if (apiBase) {
    try {
      articleEntries = await fetchPublishedArticleUrls(apiBase, siteUrl)
    }
    catch {
      articleEntries = []
    }
  }

  const xml = buildSitemapXml([...staticEntries, ...articleEntries])
  setHeader(event, 'Content-Type', 'application/xml; charset=utf-8')
  setHeader(event, 'Cache-Control', 'public, max-age=3600')
  return xml
})
