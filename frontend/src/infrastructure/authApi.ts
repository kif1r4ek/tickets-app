// Инфраструктура: клиент API авторизации.

import { jsonBody, request } from './http';

export async function login(
  username: string,
  password: string,
): Promise<string> {
  const data = await request<{ access_token: string }>('/api/auth/login', {
    method: 'POST',
    ...jsonBody({ username, password }),
  });
  return data.access_token;
}
