/** UGC 贡献 API 类型（与 backend OpenAPI 对齐） */

export type ContributionState = 'pending_review' | 'approved' | 'rejected'

export type ContributionSnapshot = {
  title_zh?: string | null
  summary_zh?: string | null
  family_zh?: string | null
  genus_zh?: string | null
  scientific_name?: string | null
  body_zh?: string | null
  aliases?: string[] | null
}

export type MeContributionItem = {
  id: string
  article_slug: string
  article_title_zh: string
  state: ContributionState
  reject_reason: string | null
  created_at: string
  reviewed_at: string | null
}

export type PaginatedMeContributions = {
  items: MeContributionItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type ContributionCreatedResponse = {
  id: string
  state: ContributionState
}

export type AdminContributionListItem = {
  id: string
  article_slug: string
  article_title_zh: string
  submitter_email: string
  state: ContributionState
  created_at: string
}

export type ArticleEditableSnapshot = {
  title_zh: string
  summary_zh: string | null
  family_zh: string | null
  genus_zh: string | null
  scientific_name: string | null
  body_zh: string | null
  aliases: string[]
}

export type AdminContributionDetail = {
  id: string
  state: ContributionState
  article_slug: string
  article_title_zh: string
  submitter_email: string
  payload: Record<string, unknown>
  current: ArticleEditableSnapshot
  created_at: string
  reviewed_at: string | null
  review_note: string | null
}

export type PaginatedAdminContributions = {
  items: AdminContributionListItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export type AdminDashboardSummary = {
  article_count: number
  pending_contributions: number
  open_reports: number
}

export type ReportReason =
  | 'misinformation'
  | 'violence'
  | 'copyright'
  | 'abuse'
  | 'spam'
  | 'other'

export type ReportStatus = 'open' | 'in_progress' | 'closed'

export type AdminReportItem = {
  id: string
  target_type: 'article' | 'note'
  target_id: string
  reason: ReportReason
  description: string | null
  status: ReportStatus
  reporter_email: string | null
  created_at: string
  resolved_at: string | null
  resolution_note: string | null
}

export type PaginatedAdminReports = {
  items: AdminReportItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export const CONTRIBUTION_STATE_LABELS: Record<ContributionState, string> = {
  pending_review: '待审核',
  approved: '已通过',
  rejected: '已驳回',
}

export type ReportCreateBody = {
  target_type: 'article' | 'note'
  target_id: string
  reason: ReportReason
  description?: string | null
}

export type ReportCreatedResponse = {
  id: string
  status: ReportStatus
}

export const REPORT_REASON_OPTIONS: { value: ReportReason, label: string }[] = [
  { value: 'misinformation', label: '虚假信息' },
  { value: 'violence', label: '暴力或有害内容' },
  { value: 'copyright', label: '版权侵权' },
  { value: 'abuse', label: '辱骂或骚扰' },
  { value: 'spam', label: '垃圾信息' },
  { value: 'other', label: '其他' },
]

export type AuditLogItem = {
  id: string
  actor_id: string | null
  action: string
  target_type: string
  target_id: string
  payload: Record<string, unknown>
  occurred_at: string
}

export type PaginatedAuditLog = {
  items: AuditLogItem[]
  page: number
  page_size: number
  total: number
  total_pages: number
}

export const AUDIT_ACTION_LABELS: Record<string, string> = {
  'contribution.approve': '贡献通过',
  'contribution.reject': '贡献驳回',
  'report.close': '举报结案',
}
