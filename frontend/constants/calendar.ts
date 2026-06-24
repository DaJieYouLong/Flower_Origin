/** 季节花历（FR-CALENDAR-01） */
export const CALENDAR_SEASONS = ['春', '夏', '秋', '冬'] as const

export type CalendarSeason = (typeof CALENDAR_SEASONS)[number]

export function inferCurrentCalendarSeason(date = new Date()): CalendarSeason {
  const month = date.getMonth() + 1
  if (month >= 3 && month <= 5)
    return '春'
  if (month >= 6 && month <= 8)
    return '夏'
  if (month >= 9 && month <= 11)
    return '秋'
  return '冬'
}
