const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

export type AuthProvider = 'google' | 'spotify';

export interface AuthStatus {
  google: boolean;
  spotify: boolean;
}

export function loginWithProvider(provider: AuthProvider): void {
  window.location.href = `${API_URL}/auth/${provider}/login`;
}

export async function getAuthStatus(signal?: AbortSignal): Promise<AuthStatus> {
  const response = await fetch(`${API_URL}/auth/status`, { signal });
  if (!response.ok) {
    throw new Error(`Error al comprobar estado de autenticación: ${response.status}`);
  }
  return response.json();
}