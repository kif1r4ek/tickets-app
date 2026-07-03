// Прикладной слой: сценарий авторизации администратора.
// Связывает инфраструктуру (authApi + sessionStorage) с презентацией.

import { useCallback, useState } from 'react';
import { login as loginRequest } from '../infrastructure/authApi';

const STORAGE_KEY = 'admin_token';

export interface UseAuth {
  token: string | null;
  isAdmin: boolean;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
}

export function useAuth(): UseAuth {
  const [token, setToken] = useState<string | null>(() =>
    sessionStorage.getItem(STORAGE_KEY),
  );

  const login = useCallback(async (username: string, password: string) => {
    const newToken = await loginRequest(username, password);
    sessionStorage.setItem(STORAGE_KEY, newToken);
    setToken(newToken);
  }, []);

  const logout = useCallback(() => {
    sessionStorage.removeItem(STORAGE_KEY);
    setToken(null);
  }, []);

  return { token, isAdmin: !!token, login, logout };
}
