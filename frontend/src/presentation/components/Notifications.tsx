// Презентация: неблокирующие уведомления (тосты) и модальное подтверждение
// вместо нативных alert()/confirm(). Доступ — через хук useNotifications().

import {
  createContext,
  useCallback,
  useContext,
  useState,
  type ReactNode,
} from 'react';

type ToastType = 'success' | 'error' | 'info';

interface Toast {
  id: number;
  message: string;
  type: ToastType;
}

interface ConfirmState {
  message: string;
  resolve: (ok: boolean) => void;
}

interface NotificationsApi {
  notify: (message: string, type?: ToastType) => void;
  confirm: (message: string) => Promise<boolean>;
}

const NotificationsContext = createContext<NotificationsApi | null>(null);

export function useNotifications(): NotificationsApi {
  const ctx = useContext(NotificationsContext);
  if (!ctx) {
    throw new Error('useNotifications требует NotificationsProvider');
  }
  return ctx;
}

export function NotificationsProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);
  const [confirmState, setConfirmState] = useState<ConfirmState | null>(null);

  const notify = useCallback((message: string, type: ToastType = 'info') => {
    const id = Date.now() + Math.random();
    setToasts((prev) => [...prev, { id, message, type }]);
    setTimeout(
      () => setToasts((prev) => prev.filter((t) => t.id !== id)),
      4000,
    );
  }, []);

  const confirm = useCallback(
    (message: string) =>
      new Promise<boolean>((resolve) => setConfirmState({ message, resolve })),
    [],
  );

  const closeConfirm = (ok: boolean) => {
    confirmState?.resolve(ok);
    setConfirmState(null);
  };

  return (
    <NotificationsContext.Provider value={{ notify, confirm }}>
      {children}

      <div className="toasts" role="status" aria-live="polite">
        {toasts.map((t) => (
          <div key={t.id} className={`toast toast-${t.type}`}>
            {t.message}
          </div>
        ))}
      </div>

      {confirmState && (
        <div className="modal-overlay" role="dialog" aria-modal="true">
          <div className="modal">
            <p>{confirmState.message}</p>
            <div className="modal-actions">
              <button className="danger" onClick={() => closeConfirm(true)}>
                Подтвердить
              </button>
              <button className="link" onClick={() => closeConfirm(false)}>
                Отмена
              </button>
            </div>
          </div>
        </div>
      )}
    </NotificationsContext.Provider>
  );
}
