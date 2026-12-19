import { useEffect, useState } from 'react';
import { reportsApi, type CategoryRow, type ReportFilters } from '../../api/reports';
import { extractErrorMessage } from '../../api/client';
import { useNotification } from '../../components/Notification';
import { Button } from '../../components/ui/Button';
import { Spinner } from '../../components/ui/Spinner';
import { Table, type Column } from '../../components/ui/Table';
import { formatMoney } from '../../utils/format';
import shared from '../../styles/shared.module.css';
import styles from './Reports.module.css';

const columns: Column<CategoryRow>[] = [
  { key: 'category', title: 'Категория' },
  { key: 'count', title: 'Операций' },
  { key: 'total', title: 'Сумма', render: (value) => formatMoney(Number(value)) },
  { key: 'average', title: 'Средняя сумма', render: (value) => formatMoney(Number(value)) },
];

export function Reports() {
  const today = new Date().toISOString().slice(0, 10);
  const [filters, setFilters] = useState<ReportFilters>({
    date_from: today.slice(0, 8) + '01',
    date_to: today,
    type: 'expense',
  });
  const [rows, setRows] = useState<CategoryRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [saving, setSaving] = useState(false);
  const notify = useNotification();

  useEffect(() => {
    if (!filters.date_from || !filters.date_to || filters.date_from > filters.date_to) {
      setError('Укажите корректные даты начала и окончания периода');
      setLoading(false);
      return;
    }
    let cancelled = false;
    setLoading(true);
    setError('');
    reportsApi.categories(filters)
      .then(({ data }) => {
        if (!cancelled) setRows(data);
      })
      .catch((err) => {
        if (!cancelled) setError(extractErrorMessage(err));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [filters]);

  const save = async (format: 'csv' | 'excel') => {
    setSaving(true);
    try {
      await reportsApi.export(filters, format);
    } catch {
      notify('Не удалось скачать отчёт', 'error');
    } finally {
      setSaving(false);
    }
  };

  const disabled = loading || saving || !!error || !rows.length;

  return (
    <div>
      <h1>Отчёт по категориям</h1>
      <div className={styles.controls}>
        <label>Тип операции
          <select value={filters.type} onChange={(e) => setFilters({ ...filters, type: e.target.value as ReportFilters['type'] })}>
            <option value="expense">Расходы</option>
            <option value="income">Доходы</option>
          </select>
        </label>
        <label>С
          <input type="date" value={filters.date_from} onChange={(e) => setFilters({ ...filters, date_from: e.target.value })} />
        </label>
        <label>По
          <input type="date" value={filters.date_to} onChange={(e) => setFilters({ ...filters, date_to: e.target.value })} />
        </label>
        <Button disabled={disabled} onClick={() => save('csv')}>Скачать CSV</Button>
        <Button disabled={disabled} onClick={() => save('excel')}>Скачать Excel</Button>
      </div>
      {loading ? <Spinner /> : error ? (
        <p role="alert" className={shared.serverError}>{error}</p>
      ) : rows.length ? (
        <div className={styles.panel}>
          <Table columns={columns} data={rows} rowKey={(row) => row.category} />
        </div>
      ) : <p className={shared.emptyState}>Нет операций за выбранный период</p>}
    </div>
  );
}
