import { useState } from 'react';
import { useUsers } from '../../hooks/useUsers';
import { useDebounce } from '../../hooks/useDebounce';
import { groupsMembersApi } from '../../api/group_members';
import { Button } from '../../components/ui/Button';
import { Spinner } from '../../components/ui/Spinner';
import { useNotification } from '../../components/Notification/NotificationContext';
import { handleApiError } from '../../utils/apiErrorHandler';
import type { UserFilters } from '../../types';
import inputStyles from '../../components/ui/Input.module.css';
import styles from './AddGroupMember.module.css';

interface AddGroupMemberProps {
  groupId: number;
  onClose: () => void;
  onSuccess: () => void;
}

export function AddGroupMember({
  groupId,
  onClose,
  onSuccess,
}: AddGroupMemberProps) {
  const showNotification = useNotification();

  const [search, setSearch] = useState('');
  const [addingUserId, setAddingUserId] = useState<number | null>(null);

  const debouncedSearch = useDebounce(search, 400);

  const filters: UserFilters = {
    page: 1,
    per_page: 10,
    sort_by: 'username',
    sort_order: 'asc',
    search: debouncedSearch || undefined,
  };

  const { users, loading, error } = useUsers(filters);

  async function handleAdd(memberId: number) {
    setAddingUserId(memberId);

    try {
      await groupsMembersApi.create(memberId, groupId);

      showNotification('Участник успешно добавлен', 'success');
      onSuccess();
      onClose();
    } catch (err) {
      showNotification(handleApiError(err), 'error');
    } finally {
      setAddingUserId(null);
    }
  }

  return (
    <div className={styles.overlay} onClick={onClose}>
      <div
        className={styles.modal}
        role="dialog"
        aria-modal="true"
        aria-labelledby="add-member-title"
        onClick={(e) => e.stopPropagation()}
      >
        <div className={styles.header}>
          <h2 id="add-member-title">Добавить участника</h2>

          <button
            type="button"
            className={styles.closeButton}
            onClick={onClose}
            aria-label="Закрыть"
          >
            ✕
          </button>
        </div>

        <input
          className={inputStyles.input}
          type="text"
          placeholder="Введите имя пользователя или ID"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />

        {loading && <Spinner />}

        {error && <p role="alert">{error}</p>}

        {!loading && !error && users.length === 0 && (
          <p>Пользователи не найдены.</p>
        )}

        {!loading && !error && users.length > 0 && (
          <div className={styles.userList}>
            {users.map((user) => (
              <div key={user.id} className={styles.userRow}>
                <span>
                  {user.username} (ID: {user.id})
                </span>

                <Button
                  onClick={() => handleAdd(user.id)}
                  disabled={addingUserId !== null}
                >
                  {addingUserId === user.id ? 'Добавление...' : 'Добавить'}
                </Button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}