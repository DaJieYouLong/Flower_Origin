import {
  CHINA_PROVINCES,
  type ChinaProvince,
  USER_PROVINCE_STORAGE_KEY,
} from '~/constants/china-regions'

function isChinaProvince(value: string): value is ChinaProvince {
  return (CHINA_PROVINCES as readonly string[]).includes(value)
}

/** 用户所在省/直辖市（localStorage；登录同步留 V1.1+） */
export function useUserRegion() {
  const province = useState<ChinaProvince | null>('user-province', () => null)
  const hydrated = useState('user-province-hydrated', () => false)

  function persist(value: ChinaProvince | null) {
    if (!import.meta.client)
      return
    if (value)
      localStorage.setItem(USER_PROVINCE_STORAGE_KEY, value)
    else
      localStorage.removeItem(USER_PROVINCE_STORAGE_KEY)
  }

  function hydrateFromStorage() {
    if (!import.meta.client || hydrated.value)
      return
    const raw = localStorage.getItem(USER_PROVINCE_STORAGE_KEY)
    if (raw && isChinaProvince(raw))
      province.value = raw
    hydrated.value = true
  }

  onMounted(hydrateFromStorage)

  function setProvince(value: ChinaProvince | null) {
    province.value = value
    persist(value)
  }

  const hasProvince = computed(() => !!province.value)

  return {
    province: readonly(province),
    hasProvince,
    setProvince,
    provinceOptions: CHINA_PROVINCES,
  }
}
