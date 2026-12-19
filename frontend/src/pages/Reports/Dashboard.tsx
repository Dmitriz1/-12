import { useEffect, useState } from 'react';
import { reportsApi, type DashboardData, type Period } from '../../api/reports';
import { extractErrorMessage } from '../../api/client';
import { Spinner } from '../../components/ui/Spinner';
import { ButtonLink } from '../../components/ui/ButtonLink';
import { formatMoney } from '../../utils/format';
import shared from '../../styles/shared.module.css';
import styles from './Reports.module.css';

export function Dashboard() {
  const [period, setPeriod] = useState<Period>('month');
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;
    setError('');
    setData(null);
    reportsApi.dashboard(period)
      .then((result) => {
        if (!cancelled) setData(result);
      })
      .catch((err) => {
        if (!cancelled) setError(extractErrorMessage(err));
      });
    return () => { cancelled = true; };
  }, [period]);

  return (
    <div>
      <h1>Обзор финансов</h1>
      <div className={styles.controls}>
        <select aria-label="Период" value={period} onChange={(e) => setPeriod(e.target.value as Period)}>
          <option value="day">Сегодня</option>
          <option value="week">Последние 7 дней</option>
          <option value="month">Последние 30 дней</option>
          <option value="year">Последние 365 дней</option>
        </select>
        <ButtonLink to="/transactions">Перейти к транзакциям</ButtonLink>
        <ButtonLink to="/reports" variant="secondary">Отчёт по категориям</ButtonLink>
      </div>
      {error ? <p role="alert" className={shared.serverError}>{error}</p> :
        data ? <Overview {...data} period={period} /> : <Spinner />}
    </div>
  );
}

function Overview({ summary, timeline, top, period }: DashboardData & { period: Period }) {
  const max = Math.max(...timeline.income, ...timeline.expense, 1);
  const cards = [
    ['Доходы', formatMoney(summary.income)],
    ['Расходы', formatMoney(summary.expense)],
    ['Баланс за период', formatMoney(summary.balance)],
    ['Операций', summary.count],
    ['Средний расход', formatMoney(summary.avg_expense)],
  ];

  return (
    <>
      <div className={styles.cards}>
        {cards.map(([label, value]) => (
          <div className={styles.panel} key={label}>
            {label}
            <strong>{value}</strong>
          </div>
        ))}
      </div>
      {!summary.count ? <p className={shared.emptyState}>Нет операций за выбранный период</p> : (
        <section className={styles.panel}>
          <h2>Динамика операций</h2>
          <p><span className={shared.amountIncome}>Доходы</span> · <span className={shared.amountExpense}>Расходы</span></p>
          <div className={styles.chart}>
            {timeline.labels.map((date, i) => {
              const label = period === 'year'
                ? date.slice(2, 7).split('-').reverse().join('.')
                : date.slice(5).split('-').reverse().join('.');
              const details = `${date} · Доходы: ${formatMoney(timeline.income[i])} · Расходы: ${formatMoney(timeline.expense[i])}`;
              return (
                <div key={date} className={styles.bucket} title={details} aria-label={details} tabIndex={0}>
                  <div className={styles.bars}>
                    <div style={{ height: `${100 * timeline.income[i] / max}%` }} />
                    <div style={{ height: `${100 * timeline.expense[i] / max}%` }} />
                  </div>
                  {label}
                </div>
              );
            })}
          </div>
        </section>
      )}
      {top.length > 0 && (
        <section className={styles.panel}>
          <h2>Крупнейшие категории расходов</h2>
          {top.map(({ category, total }) => (
            <div className={styles.category} key={category}>
              <span>{category}</span>
              <span>{formatMoney(total)}</span>
              <progress max={top[0].total} value={total} aria-label={category} />
            </div>
          ))}
        </section>
      )}
    </>
  );
}
