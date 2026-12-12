import { api } from "./client";
import type {
    TransactionFilters,
    TransactionListResponse
} from '../types';

export const groupsTransactionsApi = {
    get: async (group_id: number, filters: TransactionFilters = {}, signal?: AbortSignal) => {
        const response = await api.get<TransactionListResponse>(`/groups/${group_id}/transactions/`, {
            params: filters,
            signal 
        });
        return response.data
    },

    create: async (transaction_id: number, group_id: number) => {
        await api.post(`/groups/${group_id}/transactions/${transaction_id}`)
    },

    delete: async (transaction_id: number, group_id: number) => {
        await api.delete(`/groups/${group_id}/transactions/${transaction_id}`)
    }
}