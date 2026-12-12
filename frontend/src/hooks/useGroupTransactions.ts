import { groupsTransactionsApi } from '../api/group_transactions';
import type { Transaction, TransactionFilters } from '../types';
import { usePaginatedList } from './usePaginatedList';

export function useGroupTransactions(group_id: number, filters: TransactionFilters = {}) {
  const { data, loading, error, reload } = usePaginatedList<
    Transaction,
    TransactionFilters
  >((filters, signal) => groupsTransactionsApi.get(group_id, filters, signal), filters, [group_id]);

  return {
    transactions: data?.items ?? [],
    meta: data,
    loading,
    error,
    reload,
  };
}
