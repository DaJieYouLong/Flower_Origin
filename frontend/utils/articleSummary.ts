/** 判断页头摘要是否与百科正文重复（抓取管道常把维基 intro 同时写入 summary 与 body）。 */
export function isSummaryRedundantWithBody(summary: string, bodyMarkdown: string): boolean {
  const normalize = (raw: string) =>
    raw
      .replace(/[#>*\[\]`]/g, '')
      .replace(/\s+/g, '')
      .trim()

  const s = normalize(summary)
  const b = normalize(bodyMarkdown)
  if (!s || !b || s.length < 40)
    return false

  const head = s.slice(0, Math.min(s.length, 220))
  if (b.startsWith(head))
    return true

  const ratio = head.length / Math.max(b.length, 1)
  return ratio > 0.85 && b.includes(head.slice(0, 80))
}
