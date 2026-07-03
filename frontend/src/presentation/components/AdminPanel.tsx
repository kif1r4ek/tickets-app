import { useState } from 'react';

interface Props {
  isAdmin: boolean;
  onLogin: (username: string, password: string) => Promise<void>;
  onLogout: () => void;
}

export function AdminPanel({ isAdmin, onLogin, onLogout }: Props) {
  const [open, setOpen] = useState(false);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  if (isAdmin) {
    return (
      <div className="admin-panel">
        <span className="badge admin-badge">Администратор</span>
        <button className="link" onClick={onLogout}>
          Выйти
        </button>
      </div>
    );
  }

  if (!open) {
    return (
      <button className="link" onClick={() => setOpen(true)}>
        Войти как админ
      </button>
    );
  }

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await onLogin(username, password);
      setOpen(false);
      setUsername('');
      setPassword('');
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form className="admin-panel admin-form" onSubmit={submit}>
      <input
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        placeholder="Логин"
        autoComplete="username"
        required
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="Пароль"
        autoComplete="current-password"
        required
      />
      <button type="submit" disabled={submitting}>
        {submitting ? '…' : 'Войти'}
      </button>
      <button type="button" className="link" onClick={() => setOpen(false)}>
        Отмена
      </button>
      {error && <span className="hint hint-error">{error}</span>}
    </form>
  );
}
