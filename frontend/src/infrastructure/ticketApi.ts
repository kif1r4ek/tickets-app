// Инфраструктура: клиент REST API заявок.

import type {
  ListParams,
  Ticket,
  TicketCreatePayload,
  TicketList,
  TicketStatus,
  TicketUpdatePayload,
} from '../domain/ticket';
import { jsonBody, request } from './http';

export function fetchTickets(params: ListParams): Promise<TicketList> {
  const qs = new URLSearchParams();
  if (params.status) qs.set('status', params.status);
  if (params.priority) qs.set('priority', params.priority);
  if (params.search.trim()) qs.set('search', params.search.trim());
  qs.set('sort_by', params.sort_by);
  qs.set('sort_order', params.sort_order);
  qs.set('page', String(params.page));
  qs.set('page_size', String(params.page_size));
  return request<TicketList>(`/api/tickets?${qs}`);
}

export function createTicket(payload: TicketCreatePayload): Promise<Ticket> {
  return request<Ticket>('/api/tickets', {
    method: 'POST',
    ...jsonBody(payload),
  });
}

export function updateTicket(
  id: number,
  payload: TicketUpdatePayload,
): Promise<Ticket> {
  return request<Ticket>(`/api/tickets/${id}`, {
    method: 'PATCH',
    ...jsonBody(payload),
  });
}

export function changeStatus(
  id: number,
  status: TicketStatus,
): Promise<Ticket> {
  return request<Ticket>(`/api/tickets/${id}/status`, {
    method: 'PATCH',
    ...jsonBody({ status }),
  });
}

export function deleteTicket(id: number, token: string): Promise<void> {
  return request<void>(`/api/tickets/${id}`, {
    method: 'DELETE',
    headers: { Authorization: `Bearer ${token}` },
  });
}
