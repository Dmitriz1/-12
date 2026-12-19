import { AxiosHeaders } from 'axios';
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { reportsApi } from '../api/reports';
import { NotificationProvider } from '../components/Notification';
import { Reports } from '../pages/Reports';
import { Dashboard } from '../pages/Reports/Dashboard';

vi.mock('../api/reports', () => ({
  reportsApi: {
    categories: vi.fn(),
    dashboard: vi.fn(),
    export: vi.fn(),
  },
}));

describe('Отчёты', () => {
  it('передаёт в Excel те же фильтры, что и в таблицу', async () => {
    vi.mocked(reportsApi.categories).mockResolvedValue({
      data: [{ category: 'Работа', count: 2, total: 240, average: 120 }],
      status: 200, statusText: 'OK', headers: {}, config: { headers: new AxiosHeaders() },
    });
    render(<NotificationProvider><Reports /></NotificationProvider>);
    await screen.findByText('Работа');
    fireEvent.change(screen.getByLabelText('Тип операции'), { target: { value: 'income' } });
    await screen.findByText('Работа');
    fireEvent.click(screen.getByText('Скачать Excel'));
    const filters = vi.mocked(reportsApi.categories).mock.lastCall?.[0];
    expect(filters?.type).toBe('income');
    expect(reportsApi.export).toHaveBeenCalledWith(filters, 'excel');
    fireEvent.change(screen.getByLabelText('С'), { target: { value: '2099-12-01' } });
    expect(await screen.findByRole('alert')).toBeInTheDocument();
    expect(screen.getByText('Скачать CSV')).toBeDisabled();
  });

  it('обновляет дашборд при смене периода', async () => {
    vi.mocked(reportsApi.dashboard).mockResolvedValue({
      summary: { income: 0, expense: 15, balance: -15, count: 1, avg_expense: 15 },
      timeline: { labels: ['2026-03-01'], income: [0], expense: [15] },
      top: [{ category: 'Проезд', total: 15 }],
    });
    render(<MemoryRouter><Dashboard /></MemoryRouter>);
    expect(await screen.findByText('Проезд')).toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Период'), { target: { value: 'week' } });
    await waitFor(() => expect(reportsApi.dashboard).toHaveBeenLastCalledWith('week'));
    expect(await screen.findByText('Проезд')).toBeInTheDocument();
  });
});
