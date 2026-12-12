import { useGroups } from '../../hooks/useGroups';
import { groupsTransactionsApi } from '../../api/group_transactions';
import { useNotification } from '../../components/Notification/NotificationContext';
import { Button } from '../../components/ui/Button';
import { Spinner } from '../../components/ui/Spinner';
import { handleApiError } from '../../utils/apiErrorHandler';
import styles from './AddTransactionToGroup.module.css';
import { useState, type FormEvent } from 'react';

interface AddTransactionToGroupProps {
  transactionId: number;
  onClose: () => void;
  onSuccess: () => void;
}

export function AddTransactionToGroup({
  transactionId,
  onClose,
  onSuccess,
}: AddTransactionToGroupProps) {
  const showNotification = useNotification();

  const { groups, loading, error } = useGroups({
    page: 1,
    per_page: 100,
  });

  const [selectedGroupId, setSelectedGroupId] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();

    if (!selectedGroupId) {
      showNotification('Выберите группу', 'error');
      return;
    }

    try {
      setSubmitting(true);

      await groupsTransactionsApi.create(
        transactionId,
        Number(selectedGroupId),
      );

      showNotification('Транзакция добавлена в группу', 'success');
      onSuccess();
      onClose();
    } catch (err) {
      showNotification(handleApiError(err), 'error');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className={styles.overlay}>
      <div className={styles.modal}>
        <h2>Добавить транзакцию в группу</h2>

        {loading && <Spinner />}

        {error && (
          <p role="alert" className={styles.error}>
            {error}
          </p>
        )}

        {!loading && !error && groups.length === 0 && (
          <p>У вас пока нет групп.</p>
        )}

        {!loading && !error && groups.length > 0 && (
          <form onSubmit={handleSubmit}>
            <label htmlFor="group-select">
              Выберите группу
            </label>

            <select
              id="group-select"
              value={selectedGroupId}
              onChange={(e) => setSelectedGroupId(e.target.value)}
              disabled={submitting}
              required
            >
              <option value="">Выберите группу</option>

              {groups.map((group) => (
                <option key={group.id} value={group.id}>
                  {group.name}
                </option>
              ))}
            </select>

            <div className={styles.actions}>
              <Button
                type="button"
                variant="secondary"
                onClick={onClose}
                disabled={submitting}
              >
                Отмена
              </Button>

              <Button type="submit" disabled={submitting}>
                {submitting ? 'Добавление...' : 'Добавить'}
              </Button>
            </div>
          </form>
        )}

        {(error || groups.length === 0) && (
          <div className={styles.actions}>
            <Button variant="secondary" onClick={onClose}>
              Закрыть
            </Button>
          </div>
        )}
      </div>
    </div>
  );
}