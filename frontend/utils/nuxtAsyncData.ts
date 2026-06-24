import type { NuxtApp } from 'nuxt/app'

/** SSR payload 中已存在的 useAsyncData 结果，用于客户端 hydration 避免重复 pending。 */
export function getSSRAsyncDataCache(key: string, nuxtApp: NuxtApp) {
  return nuxtApp.payload.data[key] ?? nuxtApp.static.data[key]
}

export function hydrationAwareAsyncDataOptions(watch?: Parameters<typeof useAsyncData>[2] extends infer O
  ? O extends { watch?: infer W } ? W : never
  : never) {
  return {
    watch,
    dedupe: 'defer' as const,
    getCachedData: (key: string, nuxtApp: NuxtApp) => getSSRAsyncDataCache(key, nuxtApp),
  }
}

/** UI：仅在尚无数据时显示 loading，避免 hydration 时 pending 闪动导致 mismatch。 */
export function useShowAsyncPending(pending: Ref<boolean>, data: Ref<unknown>) {
  return computed(() => pending.value && data.value == null)
}
