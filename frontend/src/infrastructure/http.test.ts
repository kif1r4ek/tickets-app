import { afterEach, describe, expect, it, vi } from 'vitest';
import { jsonBody, request } from './http';

afterEach(() => vi.restoreAllMocks());

function mockFetch(
  body: unknown,
  init: { ok?: boolean; status?: number } = {},
) {
  const response = {
    ok: init.ok ?? true,
    status: init.status ?? 200,
    json: async () => body,
  } as Response;
  vi.stubGlobal(
    'fetch',
    vi.fn(async () => response),
  );
}

describe('jsonBody', () => {
  it('сериализует тело и добавляет заголовок авторизации', () => {
    const init = jsonBody({ a: 1 }, 'tok');
    expect(init.body).toBe('{"a":1}');
    expect((init.headers as Record<string, string>).Authorization).toBe(
      'Bearer tok',
    );
  });
  it('без токена не добавляет Authorization', () => {
    const headers = jsonBody({}, null).headers as Record<string, string>;
    expect(headers.Authorization).toBeUndefined();
  });
});

describe('request', () => {
  it('возвращает JSON при успехе', async () => {
    mockFetch({ ok: true });
    await expect(request('/x')).resolves.toEqual({ ok: true });
  });

  it('бросает сообщение из detail при ошибке', async () => {
    mockFetch({ detail: 'Заявка завершена' }, { ok: false, status: 409 });
    await expect(request('/x')).rejects.toThrow('Заявка завершена');
  });

  it('склеивает ошибки валидации Pydantic', async () => {
    mockFetch(
      { detail: [{ loc: ['body', 'title'], msg: 'too short' }] },
      { ok: false, status: 422 },
    );
    await expect(request('/x')).rejects.toThrow('title: too short');
  });

  it('сообщает о недоступности сервера, если fetch падает', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => {
        throw new Error('network');
      }),
    );
    await expect(request('/x')).rejects.toThrow('Сервер недоступен');
  });
});
