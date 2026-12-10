import { AlertCircle, CheckCircle2, Info, Loader2, X } from "lucide-react";
import type { ReactNode } from "react";
import { barColor, categoryLabel, categoryOf, categoryStyle } from "../lib";
import { useApp } from "../hooks/useApp";

export function ScoreBadge({ score }: { score: number }) {
  const cat = categoryOf(score);
  return (
    <span title={categoryLabel[cat]} className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${categoryStyle[cat]}`}>
      {score.toFixed(1)}
    </span>
  );
}

export function ScoreBar({ label, value, weight }: { label: string; value: number; weight?: number }) {
  const cat = categoryOf(value);
  return (
    <div>
      <div className="mb-1 flex justify-between text-sm">
        <span className="text-slate-600">{label}{weight !== undefined && <span className="ml-1 text-xs text-slate-400">({Math.round(weight * 100)}%)</span>}</span>
        <span className="font-medium text-slate-800">{value.toFixed(1)}</span>
      </div>
      <div className="h-2 rounded-full bg-slate-100" role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} aria-label={label}>
        <div className={`h-2 rounded-full transition-all ${barColor[cat]}`} style={{ width: `${Math.min(100, Math.max(0, value))}%` }} />
      </div>
    </div>
  );
}

export function SkillChip({ children, tone = "neutral", onRemove }: { children: ReactNode; tone?: "good" | "bad" | "neutral" | "info"; onRemove?: () => void }) {
  const tones = {
    good: "bg-emerald-50 text-emerald-700 ring-emerald-600/20", bad: "bg-red-50 text-red-700 ring-red-600/20",
    neutral: "bg-slate-100 text-slate-700 ring-slate-500/20", info: "bg-indigo-50 text-indigo-700 ring-indigo-600/20",
  };
  return (
    <span className={`inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${tones[tone]}`}>
      {children}
      {onRemove && <button type="button" aria-label={`Remove ${String(children)}`} onClick={onRemove} className="rounded hover:bg-black/10"><X size={12} /></button>}
    </span>
  );
}

export function Spinner({ label = "Loading…" }: { label?: string }) {
  return <div className="flex items-center justify-center gap-2 py-16 text-sm text-slate-500" role="status"><Loader2 className="animate-spin" size={18} />{label}</div>;
}

export function EmptyState({ icon, title, message, action }: { icon: ReactNode; title: string; message: string; action?: ReactNode }) {
  return (
    <div className="card flex flex-col items-center px-6 py-14 text-center fade-in">
      <div className="mb-3 rounded-full bg-indigo-50 p-3 text-indigo-600">{icon}</div>
      <h3 className="text-base font-semibold text-slate-800">{title}</h3>
      <p className="mt-1 max-w-md text-sm text-slate-500">{message}</p>
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="card flex items-start gap-3 border-red-200 bg-red-50 p-4 text-sm text-red-700" role="alert">
      <AlertCircle size={18} className="mt-0.5 shrink-0" />
      <div className="flex-1">{message}</div>
      {onRetry && <button className="font-medium underline" onClick={onRetry}>Retry</button>}
    </div>
  );
}

export function ToastHost() {
  const { toasts, dismiss } = useApp();
  const icon = { success: <CheckCircle2 size={18} className="text-emerald-600" />, error: <AlertCircle size={18} className="text-red-600" />, info: <Info size={18} className="text-indigo-600" /> };
  return (
    <div className="pointer-events-none fixed bottom-4 right-4 z-50 flex w-80 max-w-[calc(100vw-2rem)] flex-col gap-2" aria-live="polite">
      {toasts.map((t) => (
        <div key={t.id} className="pointer-events-auto fade-in flex items-start gap-2 rounded-lg border border-slate-200 bg-white p-3 text-sm shadow-lg">
          {icon[t.kind]}<span className="flex-1 text-slate-700">{t.message}</span>
          <button aria-label="Dismiss" onClick={() => dismiss(t.id)} className="text-slate-400 hover:text-slate-600"><X size={14} /></button>
        </div>
      ))}
    </div>
  );
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: ReactNode }) {
  return (
    <div className="mb-6 flex flex-wrap items-start justify-between gap-3">
      <div><h1 className="text-2xl font-semibold text-slate-900">{title}</h1>{subtitle && <p className="mt-1 text-sm text-slate-500">{subtitle}</p>}</div>
      {actions}
    </div>
  );
}
