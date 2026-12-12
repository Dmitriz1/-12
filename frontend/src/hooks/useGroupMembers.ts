import { groupsMembersApi } from '../api/group_members';
import type { User, UserFilters } from '../types';
import { usePaginatedList } from './usePaginatedList';

export function useGroupMembers(group_id: number, filters: UserFilters = {}) {
  const { data, loading, error, reload } = usePaginatedList<
    User,
    UserFilters
  >((filters, signal) => groupsMembersApi.get(group_id, filters, signal), filters, [group_id]);

  return {
    users: data?.items ?? [],
    meta: data,
    loading,
    error,
    reload,
  };
}
