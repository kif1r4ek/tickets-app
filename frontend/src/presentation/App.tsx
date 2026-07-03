// Презентация: корневой экран. Композирует прикладные хуки и компоненты,
// сам не обращается к сети/хранилищам напрямую.

import { useAuth } from '../application/useAuth';
import { useTickets } from '../application/useTickets';
import {
  hasActiveFilters,
  type TicketStatus,
  type TicketUpdatePayload,
} from '../domain/ticket';
import { AdminPanel } from './components/AdminPanel';
import { Filters } from './components/Filters';
import { useNotifications } from './components/Notifications';
import { Pagination } from './components/Pagination';
import { TicketForm } from './components/TicketForm';
import { TicketTable } from './components/TicketTable';

export default function App() {
  const auth = useAuth();
  const { notify, confirm } = useNotifications();
  const {
    params,
    data,
    loading,
    error,
    reload,
    updateParams,
    setPage,
    create,
    edit,
    changeStatus,
    remove,
  } = useTickets();

  const handleStatusChange = async (id: number, status: TicketStatus) => {
    try {
      await changeStatus(id, status);
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  const handleEdit = async (id: number, payload: TicketUpdatePayload) => {
    try {
      await edit(id, payload);
      notify('Заявка обновлена', 'success');
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  const handleDelete = async (id: number) => {
    if (!auth.token) return;
    if (!(await confirm(`Удалить заявку №${id}?`))) return;
    try {
      await remove(id, auth.token);
      notify(`Заявка №${id} удалена`, 'success');
    } catch (e) {
      notify((e as Error).message, 'error');
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>Учёт внутренних заявок</h1>
        <AdminPanel
          isAdmin={auth.isAdmin}
          onLogin={auth.login}
          onLogout={auth.logout}
        />
      </header>

      <TicketForm onCreate={create} />

      <Filters params={params} onChange={updateParams} />

      {error && (
        <div className="banner banner-error">
          {error}{' '}
          <button className="link" onClick={reload}>
            Повторить
          </button>
        </div>
      )}

      {loading && <div className="banner">Загрузка…</div>}

      {!loading && !error && data && data.items.length === 0 && (
        <div className="banner">
          Заявок не найдено.
          {hasActiveFilters(params) &&
            ' Попробуйте изменить фильтры или поиск.'}
        </div>
      )}

      {!loading && !error && data && data.items.length > 0 && (
        <>
          <TicketTable
            tickets={data.items}
            isAdmin={auth.isAdmin}
            onStatusChange={handleStatusChange}
            onEdit={handleEdit}
            onDelete={handleDelete}
          />
          <Pagination
            page={data.page}
            pages={data.pages}
            total={data.total}
            pageSize={params.page_size}
            onPageChange={setPage}
            onPageSizeChange={(page_size) => updateParams({ page_size })}
          />
        </>
      )}
    </div>
  );
}
