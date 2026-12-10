import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { api } from "../services/api";
import type { Job } from "../types";

export interface Toast { id: number; kind: "success" | "error" | "info"; message: string }

interface Ctx {
  jobs: Job[]; jobsLoading: boolean; activeJobId: number | null; activeJob: Job | null;
  setActiveJobId: (id: number | null) => void; refreshJobs: () => Promise<void>;
  toasts: Toast[]; notify: (kind: Toast["kind"], message: string) => void; dismiss: (id: number) => void;
}
const AppContext = createContext<Ctx | null>(null);
let toastId = 0;

export function AppProvider({ children }: { children: ReactNode }) {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [jobsLoading, setJobsLoading] = useState(true);
  const [activeJobId, setActive] = useState<number | null>(null);
  const [toasts, setToasts] = useState<Toast[]>([]);

  const dismiss = useCallback((id: number) => setToasts((t) => t.filter((x) => x.id !== id)), []);
  const notify = useCallback((kind: Toast["kind"], message: string) => {
    const id = ++toastId;
    setToasts((t) => [...t, { id, kind, message }]);
    setTimeout(() => dismiss(id), kind === "error" ? 7000 : 4000);
  }, [dismiss]);

  const refreshJobs = useCallback(async () => {
    try {
      const list = await api.listJobs();
      setJobs(list);
      setActive((cur) => (cur && list.some((j) => j.id === cur) ? cur : list[0]?.id ?? null));
    } catch (e) {
      notify("error", (e as Error).message);
    } finally {
      setJobsLoading(false);
    }
  }, [notify]);

  useEffect(() => { void refreshJobs(); }, [refreshJobs]);

  const value = useMemo<Ctx>(() => ({
    jobs, jobsLoading, activeJobId, activeJob: jobs.find((j) => j.id === activeJobId) ?? null,
    setActiveJobId: setActive, refreshJobs, toasts, notify, dismiss,
  }), [jobs, jobsLoading, activeJobId, refreshJobs, toasts, notify, dismiss]);
  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const c = useContext(AppContext);
  if (!c) throw new Error("useApp must be used inside AppProvider");
  return c;
}
