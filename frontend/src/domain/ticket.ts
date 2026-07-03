// Доменный слой: сущности предметной области и чистые правила.
// Не зависит от React, сети и хранилищ.

export type TicketStatus = 'new' | 'in_progress' | 'done';
export type TicketPriority = 'low' | 'normal' | 'high';

export interface Ticket {
  id: number;
  title: string;
  description: string | null;
  status: TicketStatus;
  priority: TicketPriority;
  created_at: string;
  updated_at: string;
}

export interface TicketList {
  items: Ticket[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TicketCreatePayload {
  title: string;
  description?: string;
  priority: TicketPriority;
}

export interface TicketUpdatePayload {
  title?: string;
  description?: string | null;
  priority?: TicketPriority;
}

export type SortBy = 'created_at' | 'priority';
export type SortOrder = 'asc' | 'desc';

export interface ListParams {
  status: TicketStatus | '';
  priority: TicketPriority | '';
  search: string;
  sort_by: SortBy;
  sort_order: SortOrder;
  page: number;
  page_size: number;
}

export const DEFAULT_PARAMS: ListParams = {
  status: '',
  priority: '',
  search: '',
  sort_by: 'created_at',
  sort_order: 'desc',
  page: 1,
  page_size: 10,
};

export const STATUS_LABELS: Record<TicketStatus, string> = {
  new: 'Новая',
  in_progress: 'В работе',
  done: 'Завершена',
};

export const PRIORITY_LABELS: Record<TicketPriority, string> = {
  low: 'Низкий',
  normal: 'Обычный',
  high: 'Высокий',
};

// --- Чистые доменные правила ---

/** Завершённую заявку нельзя редактировать/удалять и менять ей статус. */
export const isDone = (ticket: Ticket): boolean => ticket.status === 'done';

export const isTitleValid = (title: string): boolean => {
  const len = title.trim().length;
  return len >= 3 && len <= 120;
};

export const hasActiveFilters = (params: ListParams): boolean =>
  Boolean(params.search || params.status || params.priority);
