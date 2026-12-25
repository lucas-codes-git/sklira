import { Check, TriangleAlert, X } from "lucide-react";

interface ToastProps {
  message: string;
  kind: "success" | "error";
  onDismiss: () => void;
}

export function Toast({ message, kind, onDismiss }: ToastProps) {
  return (
    <div className={`toast toast-${kind}`} role="status">
      {kind === "success" ? <Check size={18} /> : <TriangleAlert size={18} />}
      <span>{message}</span>
      <button
        aria-label="Dismiss notification"
        className="icon-button"
        onClick={onDismiss}
        type="button"
      >
        <X size={16} />
      </button>
    </div>
  );
}
