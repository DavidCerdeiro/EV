import { CloseIcon } from "../../domains/configuration/components/Icons/Icons";

export interface ToastData {
  message: string;
  type: 'success' | 'error';
}

interface ToastProps {
  toast: ToastData | null;
  onClose: () => void;
}

export function Toast({ toast, onClose }: ToastProps) {
  if (!toast) return null;

  const isSuccess = toast.type === 'success';

  return (
    <div
      role="status"
      aria-live="polite"
      className={`
        fixed bottom-6 right-6 z-50 flex items-center gap-3 px-4 py-3
        bg-black rounded-md shadow-lg border text-sm text-white
        transition-all duration-300
        ${isSuccess ? 'border-emerald-600/70' : 'border-red-600/80'}
      `}
    >
      <span
        className={`w-2 h-2 rounded-full shrink-0 ${
          isSuccess ? 'bg-emerald-500' : 'bg-red-500'
        }`}
        aria-hidden="true"
      />

      <span>{toast.message}</span>

      <button
        type="button"
        onClick={onClose}
        aria-label="Cerrar notificación"
        className="ml-2 text-neutral-400 hover:text-white transition-colors cursor-pointer"
      >
        <CloseIcon />
      </button>
    </div>
  );
}