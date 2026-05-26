import type {
  AdminContributionDetail,
  AdminDashboardSummary,
  ContributionCreatedResponse,
  ContributionSnapshot,
  PaginatedAdminContributions,
  PaginatedAdminReports,
  PaginatedMeContributions,
} from '~/constants/contribution-api'

export function useContributions() {
  const api = useApiFetch()

  function listMyContributions(page = 1, pageSize = 20) {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
    })
    return api<PaginatedMeContributions>(`/api/v1/me/contributions?${params.toString()}`)
  }

  function submitContribution(slug: string, snapshot: ContributionSnapshot) {
    return api<ContributionCreatedResponse>(`/api/v1/articles/${encodeURIComponent(slug)}/contributions`, {
      method: 'POST',
      body: { snapshot },
    })
  }

  return {
    listMyContributions,
    submitContribution,
  }
}

export function useAdminContributions() {
  const api = useApiFetch()

  function listContributions(page = 1, pageSize = 20, state = 'pending_review') {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
      state,
    })
    return api<PaginatedAdminContributions>(`/api/v1/admin/contributions?${params.toString()}`)
  }

  function getContribution(id: string) {
    return api<AdminContributionDetail>(`/api/v1/admin/contributions/${encodeURIComponent(id)}`)
  }

  function approveContribution(id: string) {
    return api<AdminContributionDetail>(`/api/v1/admin/contributions/${encodeURIComponent(id)}/approve`, {
      method: 'POST',
    })
  }

  function rejectContribution(id: string, reviewNote: string) {
    return api<AdminContributionDetail>(`/api/v1/admin/contributions/${encodeURIComponent(id)}/reject`, {
      method: 'POST',
      body: { review_note: reviewNote },
    })
  }

  function dashboardSummary() {
    return api<AdminDashboardSummary>('/api/v1/admin/dashboard/summary')
  }

  function listReports(page = 1, pageSize = 20, status = 'open') {
    const params = new URLSearchParams({
      page: String(page),
      page_size: String(pageSize),
      status,
    })
    return api<PaginatedAdminReports>(`/api/v1/admin/reports?${params.toString()}`)
  }

  function closeReport(id: string, resolutionNote: string) {
    return api(`/api/v1/admin/reports/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: { status: 'closed', resolution_note: resolutionNote },
    })
  }

  return {
    listContributions,
    getContribution,
    approveContribution,
    rejectContribution,
    dashboardSummary,
    listReports,
    closeReport,
  }
}
