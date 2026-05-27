/** 清除 Nitro routeRules SWR 缓存中与 path 相关的条目（staging purge webhook）。 */
export async function clearRouteCache(path: string) {
  const normalized = path.startsWith('/') ? path : `/${path}`

  // dev：useStorage 可能阻塞 handler；联调以 webhook 200 + 手动刷新为准
  if (import.meta.dev) {
    return 0
  }

  const encoded = encodeURIComponent(normalized)
  let removed = 0

  const candidateKeys = [
    `nitro:routes:${normalized}.json`,
    `nitro:routes:${normalized}`,
    `nitro:handlers:${normalized}.json`,
    `nitro:handlers:${normalized}`,
    `nitro:routes:${encoded}.json`,
    `nitro:handlers:${encoded}.json`,
  ]

  const storage = useStorage('cache')
  for (const key of candidateKeys) {
    try {
      if (await storage.hasItem(key)) {
        await storage.removeItem(key)
        removed += 1
      }
    } catch {
      // ignore driver differences
    }
  }

  return removed
}
