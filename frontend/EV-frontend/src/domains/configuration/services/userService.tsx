const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const STORAGE_KEYS = {
  NAME: 'ev_userName',
  LOCATION: 'ev_userLocation',
} as const;

export const userStorage = {
  get: () => ({
    name: localStorage.getItem(STORAGE_KEYS.NAME) || '',
    location: localStorage.getItem(STORAGE_KEYS.LOCATION) || '',
  }),
  save: (name: string, location: string) => {
    localStorage.setItem(STORAGE_KEYS.NAME, name);
    localStorage.setItem(STORAGE_KEYS.LOCATION, location);
  },
};

export async function saveUserToBackend(name: string, cityName: string): Promise<void> {
  const response = await fetch(`${API_URL}/user/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name, city_name: cityName }),
  });

  if (!response.ok) {
    throw new Error(`Error HTTP: ${response.status}`);
  }
}