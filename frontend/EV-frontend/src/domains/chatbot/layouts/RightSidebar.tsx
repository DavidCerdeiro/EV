import { useState } from 'react';
import { InputBox } from '../components/InputBox/InputBox';
import { useUserConfig } from '../../configuration/hooks/useUserConfig';
import { useGeolocation } from '../../configuration/hooks/useGeolocation';
import { useEscapeKey } from '../../configuration/hooks/useEscape';
import { ConfigurationButton } from '../../configuration/components/ConfigurationButton/ConfigurationButton';
import { CloseIcon, GoogleIcon, MapPinIcon, SpinnerIcon, SpotifyIcon } from '../../configuration/components/Icons/Icons';
import { GeoPermissionModal } from '../../configuration/components/GeoPermissionModal/GeoPermissionModal';
import { ServiceAuthButton } from '../../configuration/components/ServiceAuthButton/ServiceAuthButton';
import { loginWithProvider } from '../../configuration/services/authService';


interface RightSidebarProps {
  isConfigOpen: boolean;
  onConfigToggle: () => void;
}

export function RightSidebar({ isConfigOpen, onConfigToggle }: RightSidebarProps) {
  const [isGeoModalOpen, setIsGeoModalOpen] = useState(false);

  const {
    name,
    setName,
    location,
    updateLocation,
    isSaving,
    locationError,
    authStatus,
    clearLocationError,
    handleSave,
  } = useUserConfig(isConfigOpen, onConfigToggle);

  const { isLocating, detectCity } = useGeolocation();

  useEscapeKey(() => {
    if (isGeoModalOpen) setIsGeoModalOpen(false);
    else if (isConfigOpen && !isSaving) onConfigToggle();
  }, isConfigOpen || isGeoModalOpen);

  const handleConfirmGeolocation = () => {
    clearLocationError();
    detectCity(
      (city) => updateLocation(city),
      () => setIsGeoModalOpen(false)
    );
  };

  return (
    <aside className="ev-sidebar-right relative">
      <ConfigurationButton
        onClick={onConfigToggle}
        aria-expanded={isConfigOpen}
        aria-controls="ev-config-sidebar"
        aria-label="Abrir menú de configuración"
      />

      {isConfigOpen && (
        <div
          className="ev-config-overlay"
          onClick={() => {
            if (!isGeoModalOpen && !isSaving) onConfigToggle();
          }}
          aria-hidden="true"
        />
      )}

      <div
        id="ev-config-sidebar"
        role="dialog"
        aria-modal="true"
        aria-labelledby="ev-config-title"
        className={`ev-config-panel ${isConfigOpen ? 'translate-x-0' : 'translate-x-full'}`}
      >
        <div className="ev-config-header">
          <h2 id="ev-config-title" className="ev-config-title">Configuración</h2>
          <button
            onClick={onConfigToggle}
            className="ev-config-close-btn disabled:opacity-50"
            aria-label="Cerrar configuración"
            title="Cerrar"
            disabled={isSaving}
          >
            <CloseIcon />
          </button>
        </div>

        <div className="ev-config-form">
          <InputBox
            id="userName"
            labelText="Nombre"
            placeholder="Ej. David"
            value={name}
            onChange={(e) => setName(e.target.value)}
            autoFocus={isConfigOpen}
          />
          <InputBox
            id="userLocation"
            labelText="Localidad"
            placeholder="Ej. Cádiz"
            value={location}
            onChange={(e) => updateLocation(e.target.value)}
            error={locationError}
            actionButton={
              <button
                onClick={() => setIsGeoModalOpen(true)}
                className="ev-icon-btn"
                title="Detectar ubicación actual"
                aria-label="Detectar ubicación actual"
                disabled={isSaving}
              >
                {isLocating ? <SpinnerIcon /> : <MapPinIcon />}
              </button>
            }
          />
          <section
            aria-labelledby="ev-connections-title"
            className="pt-4 mt-2 border-t border-red-950/60 flex flex-col gap-3"
          >
            <h3
              id="ev-connections-title"
              className="text-sm font-medium text-neutral-400"
            >
              Servicios conectados
            </h3>

            <div className="flex flex-col gap-2.5">
              <ServiceAuthButton
                serviceName="Google"
                icon={<GoogleIcon />}
                isConnected={authStatus.google}
                onClick={() => loginWithProvider('google')}
                disabled={isSaving}
              />
              <ServiceAuthButton
                serviceName="Spotify"
                icon={<SpotifyIcon />}
                isConnected={authStatus.spotify}
                onClick={() => loginWithProvider('spotify')}
                disabled={isSaving}
              />
            </div>
          </section>
        </div>

        <div className="ev-config-footer">
          <button
            type="button"
            className="ev-btn-primary disabled:opacity-50 disabled:cursor-not-allowed flex justify-center items-center"
            onClick={handleSave}
            aria-label="Guardar configuración"
            disabled={isSaving}
          >
            {isSaving && <SpinnerIcon className="h-5 w-5 text-symbiote-red mr-2" />}
            {isSaving ? 'Validando...' : 'Guardar'}
          </button>
        </div>
      </div>

      <GeoPermissionModal
        isOpen={isGeoModalOpen}
        isLocating={isLocating}
        onClose={() => setIsGeoModalOpen(false)}
        onConfirm={handleConfirmGeolocation}
      />
    </aside>
  );
}