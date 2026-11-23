import { useState, useEffect } from 'react';
import { validateCity } from '../services/locationService';
import { saveUserToBackend, userStorage } from '../services/userService';
import { getAuthStatus, type AuthStatus } from '../services/authService';

export function useUserConfig(isOpen: boolean, onSaveSuccess: () => void) {
  const [name, setName] = useState('');
  const [location, setLocation] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [locationError, setLocationError] = useState('');

  const [authStatus, setAuthStatus] = useState<AuthStatus>({
    google: false,
    spotify: false,
  });
  
  useEffect(() => {
    if (!isOpen) return;

    // 1. Cargar datos locales
    const saved = userStorage.get();
    setName(saved.name);
    setLocation(saved.location);
    setLocationError('');

    // 2. Comprobar estado real de los tokens en el backend
    const controller = new AbortController();

    getAuthStatus(controller.signal)
      .then((status) => setAuthStatus(status))
      .catch((error) => {
        if (error.name !== 'AbortError') {
          console.error('Error al obtener el estado de OAuth:', error);
        }
      });

    return () => controller.abort();
  }, [isOpen]);

  const updateLocation = (value: string) => {
    setLocation(value);
    if (locationError) setLocationError('');
  };

  const handleSave = async () => {
    setLocationError('');
    const trimmedLocation = location.trim();

    if (!trimmedLocation) {
      userStorage.save(name, '');
      onSaveSuccess();
      return;
    }

    setIsSaving(true);
    try {
      const validCity = await validateCity(trimmedLocation);

      if (!validCity) {
        setLocationError('No se ha encontrado esta ubicación. Intenta ser más específico.');
        return;
      }

      await saveUserToBackend(name, validCity);
      userStorage.save(name, validCity);
      setLocation(validCity);
      onSaveSuccess();
    } catch (error) {
      console.error('Error al guardar:', error);
      setLocationError('Error de conexión al validar o guardar la ubicación.');
    } finally {
      setIsSaving(false);
    }
  };

  return {
    name,
    setName,
    location,
    updateLocation,
    isSaving,
    locationError,
    authStatus,
    clearLocationError: () => setLocationError(''),
    handleSave,
  };
}