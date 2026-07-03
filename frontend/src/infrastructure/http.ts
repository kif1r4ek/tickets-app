// Инфраструктура: низкоуровневый HTTP-клиент.
// Единственное место, где живёт fetch и разбор ошибок FastAPI.

/** Достаёт понятное сообщение об ошибке из ответа FastAPI. */
async function extractError(resp: Response): Promise<string> {
  try {
    const data = await resp.json();
    if (typeof data.detail === 'string') return data.detail;
    if (Array.isArray(data.detail)) {
      // Ошибки валидации Pydantic
      return data.detail
        .map((e: { loc?: unknown[]; msg?: string }) => {
          const field = e.loc?.[e.loc.length - 1];
          return field ? `${field}: ${e.msg}` : e.msg;
        })
        .join('; ');
    }
  } catch {
    /* тело не JSON — вернём общий текст */
  }
  return `Ошибка запроса (HTTP ${resp.status})`;
}

export async function request<T>(url: string, init?: RequestInit): Promise<T> {
  let resp: Response;
  try {
    resp = await fetch(url, init);
  } catch {
    throw new Error('Сервер недоступен. Проверьте, что backend запущен.');
  }
  if (!resp.ok) throw new Error(await extractError(resp));
  if (resp.status === 204) return undefined as T;
  return resp.json();
}

/** Формирует RequestInit c JSON-телом и (опционально) bearer-токеном. */
export const jsonBody = (
  body: unknown,
  token?: string | null,
): RequestInit => ({
  headers: {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  },
  body: JSON.stringify(body),
});
