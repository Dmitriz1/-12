import { api } from "./client";
import type {
    UserFilters,
    UserListResponse
} from '../types';

export const groupsMembersApi = {
    get: async (group_id: number, filters: UserFilters = {}, signal?: AbortSignal) => {
        const response = await api.get<UserListResponse>(`/groups/${group_id}/members/`, {
            params: filters,
            signal
        });
        return response.data
    },

    create: async (member_id: number, group_id: number) => {
        await api.post(`/groups/${group_id}/members/${member_id}`)
    },

    delete: async (member_id: number, group_id: number) => {
        await api.delete(`/groups/${group_id}/members/${member_id}`)
    }
}