import { api } from './client';
import type { TimelineAnalytics, TransactionType } from '../types';

export type Period = 'day' | 'week' | 'month' | 'year';

export interface ReportFilters {
  date_from: string;
  date_to: string;
  type: TransactionType;
}

export interface CategoryRow {
  category: string;
  count: number;
  total: number;
  average: number;
}

export interface DashboardData {
  summary: {
    income: number;
    expense: number;
    balance: number;
    count: number;
    avg_expense: number;
  };
  timeline: TimelineAnalytics;
  top: { category: string; total: number }[];
}

const reportUrl = '/reports/analytics/sales-by-category';

async function download(url: string, filename: string, params?: ReportFilters) {
  const { data } = await api.get<Blob>(url, { params, responseType: 'blob' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(data);
  link.download = filename;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

export const reportsApi = {
  async dashboard(period: Period): Promise<DashboardData> {
    const [summary, timeline, top] = await Promise.all([
      api.get('/reports/dashboard/kpi', { params: { period } }),
      api.get('/reports/dashboard/sales-chart', { params: { period } }),
      api.get('/reports/dashboard/top-products', { params: { period, limit: 5 } }),
    ]);
    return { summary: summary.data, timeline: timeline.data, top: top.data };
  },

  categories: (params: ReportFilters) => api.get<CategoryRow[]>(reportUrl, { params }),

  export: (params: ReportFilters, format: 'csv' | 'excel') =>
    download(`${reportUrl}/${format}`, `${params.type}_${params.date_from}_${params.date_to}.${format === 'csv' ? 'csv' : 'xlsx'}`, params),

  invoice: (id: number) => download(`/reports/documents/invoice/${id}/pdf`, `invoice_${id}.pdf`),
};
