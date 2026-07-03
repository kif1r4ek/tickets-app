import { useState } from 'react';
import {
  type TicketCreatePayload,
  type TicketPriority,
  PRIORITY_LABELS,
  isTitleValid,
} from '../../domain/ticket';

interface Props {
  onCreate: (payload: TicketCreatePayload) => Promise<void>;
}

export function TicketForm({ onCreate }: Props) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<TicketPriority>('normal');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const trimmed = title.trim();
  const titleInvalid = !isTitleValid(title);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (titleInvalid || submitting) return;
    setSubmitting(true);
    setError(null);
    try {
      await onCreate({
        title: trimmed,
        description: description.trim() || undefined,
        priority,
      });
      setTitle('');
      setDescription('');
      setPriority('normal');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form className="card ticket-form" onSubmit={submit}>
      <h2>Новая заявка</h2>
      <div className="form-row">
        <label>
          Заголовок *
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="От 3 до 120 символов"
            maxLength={120}
            required
          />
          {title && titleInvalid && (
            <span className="hint hint-error">
              Заголовок должен содержать от 3 до 120 символов
            </span>
          )}
        </label>
        <label>
          Приоритет
          <select
            value={priority}
            onChange={(e) => setPriority(e.target.value as TicketPriority)}
          >
            {Object.entries(PRIORITY_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <label>
        Описание
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Необязательно, до 1000 символов"
          maxLength={1000}
          rows={2}
        />
        <span className="hint">{description.length}/1000</span>
      </label>
      {error && <div className="banner banner-error">{error}</div>}
      <button type="submit" disabled={titleInvalid || submitting}>
        {submitting ? 'Создание…' : 'Создать заявку'}
      </button>
    </form>
  );
}
