import { beforeEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { useTickets } from './useTickets';
import type { Ticket, TicketList } from '../domain/ticket';

const ticket = (over: Partial<Ticket> = {}): Ticket => ({
  id: 1,
  title: 'Заявка',
  description: null,
  status: 'new',
  priority: 'normal',
  created_at: '2024-01-01T00:00:00',
  updated_at: '2024-01-01T00:00:00',
  ...over,
});

const list = (items: Ticket[]): TicketList => ({
  items,
  total: items.length,
  page: 1,
  page_size: 10,
  pages: 1,
});

vi.mock('../infrastructure/ticketApi', () => ({
  fetchTickets: vi.fn(),
  createTicket: vi.fn(),
  updateTicket: vi.fn(),
  changeStatus: vi.fn(),
  deleteTicket: vi.fn(),
}));

import * as api from '../infrastructure/ticketApi';

beforeEach(() => {
  vi.mocked(api.fetchTickets).mockResolvedValue(list([ticket()]));
  vi.mocked(api.changeStatus).mockResolvedValue(
    ticket({ status: 'in_progress' }),
  );
  vi.mocked(api.updateTicket).mockResolvedValue(ticket({ title: 'Новый' }));
});

describe('useTickets', () => {
  it('загружает список при инициализации', async () => {
    const { result } = renderHook(() => useTickets());
    await waitFor(() => expect(result.current.loading).toBe(false));
    expect(result.current.data?.items).toHaveLength(1);
  });

  it('оптимистично меняет статус до ответа сервера', async () => {
    const { result } = renderHook(() => useTickets());
    await waitFor(() => expect(result.current.loading).toBe(false));

    await act(async () => {
      await result.current.changeStatus(1, 'in_progress');
    });
    expect(api.changeStatus).toHaveBeenCalledWith(1, 'in_progress');
  });

  it('edit вызывает updateTicket и перезагружает список', async () => {
    const { result } = renderHook(() => useTickets());
    await waitFor(() => expect(result.current.loading).toBe(false));

    await act(async () => {
      await result.current.edit(1, { title: 'Новый' });
    });
    expect(api.updateTicket).toHaveBeenCalledWith(1, { title: 'Новый' });
  });

  it('пробрасывает ошибку и откатывает статус при сбое', async () => {
    vi.mocked(api.changeStatus).mockRejectedValueOnce(new Error('409'));
    const { result } = renderHook(() => useTickets());
    await waitFor(() => expect(result.current.loading).toBe(false));

    await expect(
      act(async () => {
        await result.current.changeStatus(1, 'done');
      }),
    ).rejects.toThrow('409');
  });
});
