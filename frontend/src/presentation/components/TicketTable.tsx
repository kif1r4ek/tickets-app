import { useState } from 'react';
import {
  type Ticket,
  type TicketPriority,
  type TicketStatus,
  type TicketUpdatePayload,
  PRIORITY_LABELS,
  STATUS_LABELS,
  isDone,
  isTitleValid,
} from '../../domain/ticket';

interface Props {
  tickets: Ticket[];
  isAdmin: boolean;
  onStatusChange: (id: number, status: TicketStatus) => void;
  onEdit: (id: number, payload: TicketUpdatePayload) => Promise<void>;
  onDelete: (id: number) => void;
}

// Backend хранит время в UTC; SQLite отдаёт его без смещения,
// поэтому добавляем 'Z', чтобы браузер корректно показал локальное время.
const formatDate = (iso: string) =>
  new Date(/Z$|[+-]\d\d:\d\d$/.test(iso) ? iso : iso + 'Z').toLocaleString(
    'ru-RU',
    {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    },
  );

export function TicketTable({
  tickets,
  isAdmin,
  onStatusChange,
  onEdit,
  onDelete,
}: Props) {
  const [editingId, setEditingId] = useState<number | null>(null);
  const [draftTitle, setDraftTitle] = useState('');
  const [draftDescription, setDraftDescription] = useState('');
  const [draftPriority, setDraftPriority] = useState<TicketPriority>('normal');
  const [saving, setSaving] = useState(false);

  const startEdit = (t: Ticket) => {
    setEditingId(t.id);
    setDraftTitle(t.title);
    setDraftDescription(t.description ?? '');
    setDraftPriority(t.priority);
  };

  const cancelEdit = () => setEditingId(null);

  const saveEdit = async (id: number) => {
    if (!isTitleValid(draftTitle) || saving) return;
    setSaving(true);
    try {
      await onEdit(id, {
        title: draftTitle.trim(),
        description: draftDescription.trim() || null,
        priority: draftPriority,
      });
      setEditingId(null);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="card table-wrap">
      <table>
        <thead>
          <tr>
            <th>№</th>
            <th>Заголовок</th>
            <th>Приоритет</th>
            <th>Статус</th>
            <th>Создана</th>
            <th>Обновлена</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {tickets.map((t) => {
            const done = isDone(t);
            const editing = editingId === t.id;
            return (
              <tr key={t.id} className={done ? 'row-done' : ''}>
                <td>{t.id}</td>
                <td>
                  {editing ? (
                    <>
                      <input
                        className="edit-title"
                        value={draftTitle}
                        onChange={(e) => setDraftTitle(e.target.value)}
                        maxLength={120}
                        aria-label={`Заголовок заявки ${t.id}`}
                      />
                      <textarea
                        className="edit-desc"
                        value={draftDescription}
                        onChange={(e) => setDraftDescription(e.target.value)}
                        maxLength={1000}
                        rows={2}
                        aria-label={`Описание заявки ${t.id}`}
                      />
                    </>
                  ) : (
                    <>
                      <div className="ticket-title">{t.title}</div>
                      {t.description && (
                        <div className="ticket-desc">{t.description}</div>
                      )}
                    </>
                  )}
                </td>
                <td>
                  {editing ? (
                    <select
                      value={draftPriority}
                      onChange={(e) =>
                        setDraftPriority(e.target.value as TicketPriority)
                      }
                      aria-label={`Приоритет заявки ${t.id}`}
                    >
                      {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                    </select>
                  ) : (
                    <span className={`badge priority-${t.priority}`}>
                      {PRIORITY_LABELS[t.priority]}
                    </span>
                  )}
                </td>
                <td>
                  {done ? (
                    <span
                      className="badge status-done"
                      title="Заявка завершена: изменение статуса запрещено"
                    >
                      {STATUS_LABELS.done}
                    </span>
                  ) : (
                    <select
                      value={t.status}
                      disabled={editing}
                      onChange={(e) =>
                        onStatusChange(t.id, e.target.value as TicketStatus)
                      }
                      aria-label={`Статус заявки ${t.id}`}
                    >
                      {Object.entries(STATUS_LABELS).map(([value, label]) => (
                        <option key={value} value={value}>
                          {label}
                        </option>
                      ))}
                    </select>
                  )}
                </td>
                <td>{formatDate(t.created_at)}</td>
                <td>{formatDate(t.updated_at)}</td>
                <td className="row-actions">
                  {editing ? (
                    <>
                      <button
                        disabled={!isTitleValid(draftTitle) || saving}
                        onClick={() => saveEdit(t.id)}
                      >
                        {saving ? '…' : 'Сохранить'}
                      </button>
                      <button className="link" onClick={cancelEdit}>
                        Отмена
                      </button>
                    </>
                  ) : (
                    <>
                      <button
                        className="link"
                        disabled={done}
                        title={
                          done
                            ? 'Завершённую заявку редактировать нельзя'
                            : 'Редактировать заявку'
                        }
                        onClick={() => startEdit(t)}
                      >
                        Изменить
                      </button>
                      {isAdmin && (
                        <button
                          className="danger"
                          disabled={done}
                          title={
                            done
                              ? 'Завершённую заявку удалить нельзя'
                              : 'Удалить заявку'
                          }
                          onClick={() => onDelete(t.id)}
                        >
                          Удалить
                        </button>
                      )}
                    </>
                  )}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
