import type { ReactNode } from 'react';

interface ServiceAuthButtonProps {
  serviceName: string;
  icon: ReactNode;
  isConnected?: boolean;
  onClick?: () => void;
  disabled?: boolean;
}

export function ServiceAuthButton({
  serviceName,
  icon,
  isConnected,
  onClick,
  disabled = false,
}: ServiceAuthButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      aria-label={`Conectar cuenta de ${serviceName}`}
      className="
        w-full flex items-center justify-between px-4 py-3
        bg-black border border-red-900/60 rounded-md
        text-white text-sm font-medium
        transition-colors duration-200
        hover:bg-red-950/30 hover:border-red-600/80
        focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-red-600 focus-visible:ring-offset-2 focus-visible:ring-offset-black
        disabled:opacity-50 disabled:cursor-not-allowed
        cursor-pointer
      "
    >
      <span className="flex items-center gap-3">
        {icon}
        <span>{serviceName}</span>
      </span>

      <span className="flex items-center gap-2 text-xs font-normal">
        {isConnected ? (
          <>
            <span className="w-2 h-2 rounded-full bg-emerald-500" aria-hidden="true" />
            <span className="text-emerald-400">Conectado</span>
          </>
        ) : (
          <span className="text-neutral-400">Conectar</span>
        )}
      </span>
    </button>
  );
}