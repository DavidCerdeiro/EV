import { useState, useEffect } from 'react';
import type { ToastData } from '../../../shared/components/Toast';

const PROVIDER_LABELS: Record<string, string> = {
  google: 'Google',
  spotify: 'Spotify',
};

export function useAuthCallbackToast() {
  const [toast, setToast] = useState<ToastData | null>(null);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const authStatus = params.get('auth');
    const providerKey = params.get('provider') ?? '';
    const providerName = PROVIDER_LABELS[providerKey] || 'el servicio';

    if (authStatus === 'success') {
      setToast({
        type: 'success',
        message: `Cuenta de ${providerName} conectada correctamente.`,
      });
    } else if (authStatus === 'error') {
      setToast({
        type: 'error',
        message: `No se pudo conectar con ${providerName}. Inténtalo de nuevo.`,
      });
    }

    if (authStatus) {
      // Limpia los query params de la barra de direcciones sin recargar la página
      window.history.replaceState({}, '', window.location.pathname);
    }
  }, []);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(null), 4500);
    return () => clearTimeout(timer);
  }, [toast]);

  return {
    toast,
    dismissToast: () => setToast(null),
  };
}