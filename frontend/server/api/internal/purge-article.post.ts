import { clearRouteCache } from '../../utils/routeCache'

export default defineEventHandler(async (event) => {
  const config = useRuntimeConfig()
  const expectedSecret = String(config.purgeSecret ?? '')
  const providedSecret = getHeader(event, 'x-purge-secret') ?? ''

  if (!expectedSecret || providedSecret !== expectedSecret) {
    throw createError({ statusCode: 401, statusMessage: 'purge_unauthorized' })
  }

  const body = await readBody<{ slug?: string }>(event)
  const slug = body?.slug?.trim()
  if (!slug) {
    throw createError({ statusCode: 422, statusMessage: 'slug_required' })
  }

  const path = `/p/${slug}`
  let removed = 0
  try {
    removed = await clearRouteCache(path)
  } catch (error) {
    console.error('[purge-article] clearRouteCache failed', error)
  }

  return {
    status: 'ok',
    path,
    removed,
  }
})
