export default defineEventHandler((event) => {
  const config = useRuntimeConfig()
  const siteUrl = String(config.public.siteUrl ?? '').replace(/\/$/, '')
  const noindex = String(config.public.robotsNoindex).toLowerCase() === 'true'

  const lines = [
    'User-agent: *',
    ...(noindex ? ['Disallow: /'] : [
      'Allow: /',
      'Disallow: /admin/',
      'Disallow: /me/',
      'Disallow: /login',
      'Disallow: /register',
      'Disallow: /auth/',
      'Disallow: /forgot-password',
      'Disallow: /reset-password',
    ]),
    `Sitemap: ${siteUrl}/sitemap.xml`,
    '',
  ]

  setHeader(event, 'Content-Type', 'text/plain; charset=utf-8')
  setHeader(event, 'Cache-Control', 'public, max-age=3600')
  return lines.join('\n')
})
