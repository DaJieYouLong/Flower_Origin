const COMPARE_STORAGE_KEY = 'fo:compare_selection'
export const COMPARE_MAX = 2

export type CompareSelectionItem = {
  slug: string
  title_zh: string
  cover_url?: string | null
}

function readStored(): CompareSelectionItem[] {
  if (!import.meta.client)
    return []
  try {
    const raw = sessionStorage.getItem(COMPARE_STORAGE_KEY)
    if (!raw)
      return []
    const parsed = JSON.parse(raw) as unknown
    if (!Array.isArray(parsed))
      return []
    return parsed.filter(
      (item): item is CompareSelectionItem =>
        typeof item === 'object'
        && item !== null
        && typeof (item as CompareSelectionItem).slug === 'string'
        && typeof (item as CompareSelectionItem).title_zh === 'string',
    ).slice(0, COMPARE_MAX)
  }
  catch {
    return []
  }
}

function writeStored(items: CompareSelectionItem[]) {
  if (!import.meta.client)
    return
  sessionStorage.setItem(COMPARE_STORAGE_KEY, JSON.stringify(items.slice(0, COMPARE_MAX)))
}

export type CompareAddResult = 'added' | 'removed' | 'full' | 'unchanged'

/** 对比篮：最多 2 条（FR-COMPARE-01） */
export function useCompareSelection() {
  const items = useState<CompareSelectionItem[]>('compare-selection', () => [])

  onMounted(() => {
    if (items.value.length === 0)
      items.value = readStored()
  })

  watch(items, (value) => writeStored(value), { deep: true })

  const count = computed(() => items.value.length)
  const isFull = computed(() => count.value >= COMPARE_MAX)

  function isSelected(slug: string) {
    return items.value.some((item) => item.slug === slug)
  }

  function remove(slug: string) {
    const next = items.value.filter((item) => item.slug !== slug)
    items.value = next
  }

  function clear() {
    items.value = []
  }

  function add(item: CompareSelectionItem): CompareAddResult {
    if (isSelected(item.slug))
      return 'unchanged'
    if (items.value.length >= COMPARE_MAX)
      return 'full'
    items.value = [...items.value, item]
    return 'added'
  }

  function toggle(item: CompareSelectionItem): CompareAddResult {
    if (isSelected(item.slug)) {
      remove(item.slug)
      return 'removed'
    }
    return add(item)
  }

  /** 已满时替换最早加入的一条 */
  function replaceOldest(item: CompareSelectionItem) {
    if (isSelected(item.slug))
      return
    if (items.value.length < COMPARE_MAX) {
      add(item)
      return
    }
    items.value = [items.value[1]!, item]
  }

  function comparePath() {
    if (items.value.length === 0)
      return '/compare'
    const query: Record<string, string> = { a: items.value[0]!.slug }
    if (items.value[1])
      query.b = items.value[1].slug
    return { path: '/compare', query }
  }

  return {
    items: readonly(items),
    count,
    isFull,
    isSelected,
    add,
    toggle,
    remove,
    clear,
    replaceOldest,
    comparePath,
    COMPARE_MAX,
  }
}
