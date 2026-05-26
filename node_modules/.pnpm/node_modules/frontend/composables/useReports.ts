import type {
  AuditLogItem,
  PaginatedAuditLog,
  ReportCreateBody,
  ReportCreatedResponse,
} from '~/constants/contribution-api'

export function useReports() {
  const api = useApiFetch()

  function submitReport(body: ReportCreateBody) {
    return api<ReportCreatedResponse>('/api/v1/reports', {
      method: 'POST',
      body,
    })
  }

  return { submitReport }
}

export function useAdminAudit() {
  const api = useApiFetch()

  function listAuditLog(page = 1, pageSize = 50) {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    })
    return api<PaginatedAuditLog>(`/api/v1/admin/audit-log?${params.toString()}`)
  }

  return { listAuditLog }
}

export type { AuditLogItem, PaginatedAuditLog }
