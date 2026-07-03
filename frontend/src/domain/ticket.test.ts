import { describe, expect, it } from 'vitest';
import {
  DEFAULT_PARAMS,
  hasActiveFilters,
  isDone,
  isTitleValid,
  type ListParams,
  type Ticket,
} from './ticket';

const makeTicket = (over: Partial<Ticket> = {}): Ticket => ({
  id: 1,
  title: 'Заявка',
  description: null,
  status: 'new',
  priority: 'normal',
  created_at: '2024-01-01T00:00:00',
  updated_at: '2024-01-01T00:00:00',
  ...over,
});

describe('isTitleValid', () => {
  it('отклоняет слишком короткий и слишком длинный заголовок', () => {
    expect(isTitleValid('ab')).toBe(false);
    expect(isTitleValid('x'.repeat(121))).toBe(false);
  });
  it('принимает корректный заголовок (с обрезкой пробелов)', () => {
    expect(isTitleValid('  Заявка  ')).toBe(true);
  });
});

describe('isDone', () => {
  it('распознаёт завершённую заявку', () => {
    expect(isDone(makeTicket({ status: 'done' }))).toBe(true);
    expect(isDone(makeTicket({ status: 'new' }))).toBe(false);
  });
});

describe('hasActiveFilters', () => {
  it('false при параметрах по умолчанию', () => {
    expect(hasActiveFilters(DEFAULT_PARAMS)).toBe(false);
  });
  it('true при заданном поиске/фильтре', () => {
    const params: ListParams = { ...DEFAULT_PARAMS, search: 'принтер' };
    expect(hasActiveFilters(params)).toBe(true);
  });
});
