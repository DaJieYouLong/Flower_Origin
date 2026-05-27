/** 在纯文本中高亮 query，返回可安全用于 v-html 的片段（仅包裹 <mark>）。 */
export function highlightQueryInText(text: string, query: string): string {
  const trimmed = query.trim()
  if (!trimmed || !text)
    return escapeHtml(text)

  const lowerText = text.toLowerCase()
  const lowerQuery = trimmed.toLowerCase()
  const index = lowerText.indexOf(lowerQuery)
  if (index < 0)
    return escapeHtml(text)

  const before = escapeHtml(text.slice(0, index))
  const match = escapeHtml(text.slice(index, index + trimmed.length))
  const after = escapeHtml(text.slice(index + trimmed.length))
  return `${before}<mark class="rounded bg-primary-muted/70 px-0.5">${match}</mark>${after}`
}

function escapeHtml(value: string): string {
  return value
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
}
