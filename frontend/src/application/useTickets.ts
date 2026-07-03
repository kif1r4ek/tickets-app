// Прикладной слой: сценарии работы со списком заявок.
// Хранит параметры выборки, загружает данные и оркестрирует действия
// (в т.ч. оптимистичное обновление статуса).

import { useCallback, useEffect, useState } from 'react';
import {
  changeStatus as apiChangeStatus,
  createTicket as apiCreateTicket,
  deleteTicket as apiDeleteTicket,
  updateTicket as apiUpdateTicket,
  fetchTickets,
} from '../infrastructure/ticketApi';
import {
  DEFAULT_PARAMS,
  type ListParams,
  type TicketCreatePayload,
  type TicketList,
  type TicketStatus,
  type TicketUpdatePayload,
} from '../domain/ticket';

export interface UseTickets {
  params: ListParams;
  data: TicketList | null;
  loading: boolean;
  error: string | null;
  reload: () => void;
  updateParams: (patch: Partial<ListParams>) => void;
  setPage: (page: number) => void;
  create: (payload: TicketCreatePayload) => Promise<void>;
  edit: (id: number, payload: TicketUpdatePayload) => Promise<void>;
  changeStatus: (id: number, status: TicketStatus) => Promise<void>;
  remove: (id: number, token: string) => Promise<void>;
}

export function useTickets(): UseTickets {
  const [params, setParams] = useState<ListParams>(DEFAULT_PARAMS);
  const [data, setData] = useState<TicketList | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async (p: ListParams) => {
    setLoading(true);
    setError(null);
    try {
      setData(await fetchTickets(p));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setLoading(false);
    }
  }, []);

  // Поиск с debounce, остальные параметры — сразу.
  useEffect(() => {
    const timer = setTimeout(() => load(params), params.search ? 300 : 0);
    return () => clearTimeout(timer);
  }, [params, load]);

  const reload = useCallback(() => load(params), [load, params]);

  // Любое изменение фильтра/поиска сбрасывает страницу на первую.
  const updateParams = useCallback(
    (patch: Partial<ListParams>) =>
      setParams((prev) => ({ ...prev, page: 1, ...patch })),
    [],
  );

  const setPage = useCallback(
    (page: number) => setParams((prev) => ({ ...prev, page })),
    [],
  );

  const create = useCallback(
    async (payload: TicketCreatePayload) => {
      await apiCreateTicket(payload);
      reload();
    },
    [reload],
  );

  const edit = useCallback(
    async (id: number, payload: TicketUpdatePayload) => {
      await apiUpdateTicket(id, payload);
      reload();
    },
    [reload],
  );

  const changeStatus = useCallback(
    async (id: number, status: TicketStatus) => {
      // Оптимистично обновляем UI, при ошибке откатываемся.
      const snapshot = data;
      setData((d) =>
        d
          ? {
              ...d,
              items: d.items.map((t) => (t.id === id ? { ...t, status } : t)),
            }
          : d,
      );
      try {
        await apiChangeStatus(id, status);
        reload();
      } catch (e) {
        setData(snapshot);
        throw e;
      }
    },
    [data, reload],
  );

  const remove = useCallback(
    async (id: number, token: string) => {
      await apiDeleteTicket(id, token);
      // Если удалили последний элемент на странице — шаг назад.
      if (data && data.items.length === 1 && params.page > 1) {
        setParams((p) => ({ ...p, page: p.page - 1 }));
      } else {
        reload();
      }
    },
    [data, params.page, reload],
  );

  return {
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
  };
}
