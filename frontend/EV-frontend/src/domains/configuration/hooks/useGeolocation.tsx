import { useState } from 'react';
import { getCityFromCoords } from '../services/locationService';

export function useGeolocation() {
  const [isLocating, setIsLocating] = useState(false);

  const detectCity = (onSuccess: (city: string) => void, onFinally?: () => void) => {
    if (!navigator.geolocation) {
      alert('Tu navegador no soporta geolocalización.');
      onFinally?.();
      return;
    }

    setIsLocating(true);

    navigator.geolocation.getCurrentPosition(
      async ({ coords }) => {
        try {
          const city = await getCityFromCoords(coords.latitude, coords.longitude);
          if (city) onSuccess(city);
        } catch (error) {
          console.error('Error al obtener la ciudad:', error);
        } finally {
          setIsLocating(false);
          onFinally?.();
        }
      },
      (error) => {
        console.error('Error de geolocalización:', error);
        setIsLocating(false);
        onFinally?.();
      }
    );
  };

  return { isLocating, detectCity };
}