import { useEffect, useState, useMemo, useCallback, type FormEvent } from 'react';
import { transactionsApi } from '../../api/transactions';
import { reportsApi } from '../../api/reports';
import { useTransactions } from '../../hooks/useTransactions';
import { useNotification } from '../../components/Notification/NotificationContext';
import { useDebounce } from '../../hooks/useDebounce';
import { BalanceSummary } from '../../components/transactions/BalanceSummary';
import { Button } from '../../components/ui/Button';
import { ButtonLink } from '../../components/ui/ButtonLink';
import { Pagination } from '../../components/ui/Pagination';
import { Spinner } from '../../components/ui/Spinner';
import { SortableHeader } from '../../components/ui/SortableHeader';
import { Table, type Column } from '../../components/ui/Table';
import { formatCurrency, formatDate } from '../../utils/format';
import { handleApiError } from '../../utils/apiErrorHandler';
import inputStyles from '../../components/ui/Input.module.css';
import shared from '../../styles/shared.module.css';
import type { SortOrder, TransactionFilters, TransactionType, Transaction } from '../../types';
import styles from './Transactions.module.css';
import { AddTransactionToGroup } from './AddTransactionToGroup';

const PER_PAGE = 10;

const FILTER_LABELS: Record<string, string> = {
  search: 'Поиск',
  category: 'Категория',
  type: 'Тип',
  min_amount: 'Мин. сумма',
  max_amount: 'Макс. сумма',
};

export function Transactions() {
  const showNotification = useNotification();

  // Чистый JS парсер URL параметров вместо useSearchParams
  const getUrlParams = () => new URLSearchParams(window.location.search);

  // Инициализация из параметров строки браузера
  const [page, setPage] = useState<number>(() => Number(getUrlParams().get('page')) || 1)
  const [sortBy, setSortBy] = useState<NonNullable<TransactionFilters['sort_by']>>(() =>
    (getUrlParams().get('sort_by') as any) || 'created_at'
  );
  const [sortOrder, setSortOrder] = useState<SortOrder>(() =>
    (getUrlParams().get('sort_order') as SortOrder) || 'desc'
  );

  const [searchDraft, setSearchDraft] = useState(() => getUrlParams().get('search') || '');
  const [categoryDraft, setCategoryDraft] = useState(() => getUrlParams().get('category') || '');
  const [typeDraft, setTypeDraft] = useState<'' | TransactionType>(() =>
    (getUrlParams().get('type') as any) || ''
  );
  const [minAmountDraft, setMinAmountDraft] = useState(() => getUrlParams().get('min_amount') || '');
  const [maxAmountDraft, setMaxAmountDraft] = useState(() => getUrlParams().get('max_amount') || '');

  const [appliedFilters, setAppliedFilters] = useState({
    search: getUrlParams().get('search') || '',
    category: getUrlParams().get('category') || '',
    type: getUrlParams().get('type') || '',
    min_amount: getUrlParams().get('min_amount') || '',
    max_amount: getUrlParams().get('max_amount') || '',
  });

  const debouncedSearch = useDebounce(searchDraft, 500);

  const [selectedTransactionId, setSelectedTransactionId] =useState<number | null>(null);

  useEffect(() => {
    if (debouncedSearch.trim().length === 1) return;
    setAppliedFilters(prev => {
      if (prev.search === debouncedSearch.trim()) return prev;
      setPage(1);
      return { ...prev, search: debouncedSearch.trim() };
    });
  }, [debouncedSearch]);

  // Синхронизация с URL
  useEffect(() => {
    const params = new URLSearchParams();

    if (page > 1) params.set('page', String(page));
    if (sortBy !== 'created_at') params.set('sort_by', sortBy);
    if (sortOrder !== 'desc') params.set('sort_order', sortOrder);

    Object.entries(appliedFilters).forEach(([key, value]) => {
      if (value !== undefined && value !== '') {
        params.set(key, String(value));
      }
    });

    const newRelativePathQuery = window.location.pathname + '?' + params.toString();
    window.history.pushState(null, '', newRelativePathQuery);
  }, [appliedFilters, page, sortBy, sortOrder]);

  const finalFilters: TransactionFilters = useMemo(() => ({
    page,
    per_page: PER_PAGE,
    sort_by: sortBy,
    sort_order: sortOrder,
    search: appliedFilters.search || undefined,
    category: appliedFilters.category || undefined,
    type: (appliedFilters.type as TransactionType) || undefined,
    min_amount: appliedFilters.min_amount ? Number(appliedFilters.min_amount) : undefined,
    max_amount: appliedFilters.max_amount ? Number(appliedFilters.max_amount) : undefined,
  }), [page, sortBy, sortOrder, appliedFilters]);

  const { transactions, meta, loading, error, reload } = useTransactions(finalFilters);

  useEffect(() => {
    if (!loading && meta && meta.items.length === 0 && page > 1) {
      setPage(Math.max(1, meta.total_pages));
    }
  }, [loading, meta, page]);

  const handleSort = useCallback((field: string) => {
    if (sortBy === field) {
      setSortOrder(prev => (prev === 'asc' ? 'desc' : 'asc'));
    } else {
      setSortBy(field as any);
      setSortOrder('asc');
    }
    setPage(1);
  }, [sortBy]);

  const handleApplyFilters = (e: FormEvent) => {
    e.preventDefault();
    if (searchDraft.trim().length === 1) {
      showNotification('Введите минимум 2 символа для поиска', 'error');
      return;
    }
    if (minAmountDraft && maxAmountDraft && Number(minAmountDraft) > Number(maxAmountDraft)) {
      showNotification('Минимальная сумма не может быть больше максимальной', 'error');
      return;
    }
    setAppliedFilters({
      search: searchDraft.trim(),
      category: categoryDraft.trim(),
      type: typeDraft,
      min_amount: minAmountDraft,
      max_amount: maxAmountDraft,
    });
    setPage(1);
  };

  const handleResetAll = useCallback(() => {
    setSearchDraft('');
    setCategoryDraft('');
    setTypeDraft('');
    setMinAmountDraft('');
    setMaxAmountDraft('');
    setAppliedFilters({ search: '', category: '', type: '', min_amount: '', max_amount: '' });
    setPage(1);
  }, []);

  const handleRemoveChip = useCallback((key: string) => {
    if (key === 'search') setSearchDraft('');
    if (key === 'category') setCategoryDraft('');
    if (key === 'type') setTypeDraft('');
    if (key === 'min_amount') setMinAmountDraft('');
    if (key === 'max_amount') setMaxAmountDraft('');

    setAppliedFilters(prev => ({ ...prev, [key]: '' }));
    setPage(1);
  }, []);

  const [deletingId, setDeletingId] = useState<number | null>(null);
  const handleDelete = async (id: number) => {
    if (!window.confirm('Вы действительно хотите удалить эту транзакцию?')) return;
    try {
      setDeletingId(id);
      await transactionsApi.delete(id);
      showNotification('Транзакция удалена', 'success');
      reload();
    } catch (err) {
      showNotification(handleApiError(err), 'error');
    } finally {
      setDeletingId(null);
    }
  };

  const activeChips = useMemo(() => {
    return Object.entries(appliedFilters).filter(([_, val]) => val !== '');
  }, [appliedFilters]);

  const downloadInvoice = async (id: number) => {
    try {
      await reportsApi.invoice(id);
    } catch {
      showNotification('Не удалось скачать квитанцию', 'error');
    }
  };

  const columns: Column<Transaction>[] = [
    { key: 'title', title: <SortableHeader label="Название" field="title" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} /> },
    { key: 'category', title: <SortableHeader label="Категория" field="category" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} /> },
    {
      key: 'type',
      title: 'Тип',
      render: (value) => (
        <span className={`${shared.badge} ${value === 'income' ? shared.badgeIncome : shared.badgeExpense}`}>
          {value === 'income' ? 'Доход' : 'Расход'}
        </span>
      ),
    },
    {
      key: 'amount',
      title: <SortableHeader label="Сумма" field="amount" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      cellClassName: (row) => (row.type === 'income' ? shared.amountIncome : shared.amountExpense),
      render: (value, row) => (
        <>
          {row.type === 'income' ? '+' : '-'}
          {formatCurrency(value as number)}
        </>
      ),
    },
    {
      key: 'created_at',
      title: <SortableHeader label="Дата" field="created_at" sortBy={sortBy} sortOrder={sortOrder} onSort={handleSort} />,
      render: (value) => formatDate(String(value)),
    },
    {
      key: 'id',
      title: '',
      render: (_, row) => (
        <div className={shared.rowActions}>
          <Button variant="secondary" onClick={() => setSelectedTransactionId(row.id)}>+</Button>
          <Button variant="secondary" aria-label={`Скачать PDF для ${row.title}`} onClick={() => downloadInvoice(row.id)}>Скачать PDF</Button>
          <ButtonLink to={`/transactions/${row.id}/edit`} aria-label={`Редактировать ${row.title}`} variant="secondary">Редактировать</ButtonLink>
          <Button variant="danger" aria-label={`Удалить ${row.title}`} onClick={() => handleDelete(row.id)} disabled={deletingId === row.id}>
            {deletingId === row.id ? '...' : '✕'}
          </Button>
        </div>
      ),
    },
  ];

  return (
    <div>
      <div className={shared.pageHeader}>
        <h1>Транзакции</h1>
        <ButtonLink to="/transactions/new">Добавить транзакцию</ButtonLink>
      </div>

      <BalanceSummary transactions={transactions} />

      <section className={styles.panel} style={{ marginBottom: '16px' }}>
        <form className={shared.toolbar} onSubmit={handleApplyFilters} aria-label="Панель фильтров">
          <div className={shared.toolbarGrow}>
            <label htmlFor="search-field" className={inputStyles.label}>Поиск</label>
            <input
              id="search-field"
              className={inputStyles.input}
              placeholder="Название операции..."
              value={searchDraft}
              onChange={(e) => setSearchDraft(e.target.value)}
            />
          </div>
          <div>
            <label htmlFor="category-field" className={inputStyles.label}>Категория</label>
            <input
              id="category-field"
              className={inputStyles.input}
              placeholder="Напр: Еда"
              value={categoryDraft}
              onChange={(e) => setCategoryDraft(e.target.value)}
            />
          </div>
          <div>
            <label htmlFor="type-field" className={inputStyles.label}>Тип</label>
            <select
              id="type-field"
              className={inputStyles.input}
              value={typeDraft}
              onChange={(e) => setTypeDraft(e.target.value as any)}
            >
              <option value="">Все операции</option>
              <option value="income">Только доходы</option>
              <option value="expense">Только расходы</option>
            </select>
          </div>
          <div>
            <label className={inputStyles.label}>Сумма (От — До)</label>
            <div style={{ display: 'flex', gap: '4px' }}>
              <input
                type="number"
                className={inputStyles.input}
                style={{ width: '90px' }}
                placeholder="Мин"
                value={minAmountDraft}
                onChange={(e) => setMinAmountDraft(e.target.value)}
              />
              <input
                type="number"
                className={inputStyles.input}
                style={{ width: '90px' }}
                placeholder="Макс"
                value={maxAmountDraft}
                onChange={(e) => setMaxAmountDraft(e.target.value)}
              />
            </div>
          </div>
          <div style={{ display: 'flex', gap: '8px', alignItems: 'flex-end' }}>
            <Button type="submit" variant="primary">Применить фильтры</Button>
            <Button type="button" variant="secondary" onClick={handleResetAll}>Сбросить</Button>
          </div>
        </form>

        {activeChips.length > 0 && (
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '8px', marginTop: '12px', alignItems: 'center' }}>
            <span style={{ fontSize: '0.85rem', color: 'var(--color-text-secondary)' }}>Активные фильтры:</span>
            {activeChips.map(([key, value]) => (
              <div key={key} style={{
                display: 'inline-flex',
                alignItems: 'center',
                gap: '6px',
                padding: '4px 10px',
                background: '#e3f2fd',
                borderRadius: '16px',
                fontSize: '0.85rem',
                color: '#1e88e5',
                fontWeight: 500
              }}>
                {FILTER_LABELS[key] || key}: {value === 'income' ? 'Доход' : value === 'expense' ? 'Расход' : value}
                <button type="button" onClick={() => handleRemoveChip(key)} style={{
                  background: 'none', border: 'none', color: '#1e88e5', cursor: 'pointer', fontWeight: 'bold', padding: '0 4px'
                }}>✕</button>
              </div>
            ))}
            <Button variant="ghost" onClick={handleResetAll} style={{ padding: '2px 8px', fontSize: '0.8rem' }}>
              Очистить все
            </Button>
          </div>
        )}
      </section>

      {loading && <Spinner />}

      {error && (
        <div style={{ textAlign: 'center', padding: '24px', color: 'red' }}>
          <p role="alert">{error}</p>
          <Button variant="secondary" onClick={reload} style={{ marginTop: '8px' }}>
            Повторить
          </Button>
        </div>
      )}

      {!loading && !error && transactions.length === 0 && (
        <div style={{ textAlign: 'center', padding: '24px' }}>
          <p>{activeChips.length ? 'Транзакций пока нет по выбранным фильтрам.' : 'Транзакций пока нет'}</p>
          {activeChips.length > 0 && (
            <Button variant="secondary" onClick={handleResetAll} style={{ marginTop: '8px' }}>
              Сбросить фильтры
            </Button>
          )}
        </div>
      )}

      {!loading && !error && transactions.length > 0 && (
        <div style={{ overflowX: 'auto' }}>
          <Table
            data={transactions}
            columns={columns}
            rowKey={(tx) => tx.id}
          />
        </div>
      )}

      {meta && !error && meta.total_pages > 1 && (
        <Pagination
          page={page}
          totalPages={meta.total_pages}
          onPageChange={setPage}
        />
      )}
      {selectedTransactionId !== null && (
        <AddTransactionToGroup
          transactionId={selectedTransactionId}
          onClose={() => setSelectedTransactionId(null)}
          onSuccess={reload}
        />
      )}
    </div>
  );
}
