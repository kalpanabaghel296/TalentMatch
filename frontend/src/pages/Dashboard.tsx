import { FileSearch, Sparkles, Trophy, Users, Gauge, ClipboardCheck } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { EmptyState, ErrorState, PageHeader, ScoreBadge, Spinner } from "../components/ui";
import { useApp } from "../hooks/useApp";
import { useAsync } from "../hooks/useAsync";
import { api } from "../services/api";

const BUCKETS = ["0-20", "20-40", "40-60", "60-80", "80-100"];
const bucketColor = ["#cbd5e1", "#cbd5e1", "#fbbf24", "#34d399", "#10b981"];

export function LoadDemoButton({ label = "Load sample data" }: { label?: string }) {
  const { refreshJobs, setActiveJobId, notify } = useApp();
  const [busy, setBusy] = useState(false);
  const nav = useNavigate();
  const go = async () => {
    setBusy(true);
    try {
      const r = await api.loadDemo("ai_ml_engineer");
      await refreshJobs();
      setActiveJobId(r.job_id);
      notify("success", `Analyzed ${r.processed} sample resumes (${r.embedding_backend}).`);
      nav("/rankings");
    } catch (e) { notify("error", (e as Error).message); } finally { setBusy(false); }
  };
  return <button className="btn-primary" onClick={go} disabled={busy}><Sparkles size={16} />{busy ? "Analyzing 12 resumes…" : label}</button>;
}

function Stat({ icon, label, value, hint }: { icon: React.ReactNode; label: string; value: string | number; hint?: string }) {
  return (
    <div className="card p-5">
      <div className="flex items-center gap-2 text-sm text-slate-500"><span className="text-indigo-600">{icon}</span>{label}</div>
      <div className="mt-2 text-3xl font-semibold text-slate-900">{value}</div>
      {hint && <div className="mt-1 truncate text-xs text-slate-400">{hint}</div>}
    </div>
  );
}

export default function Dashboard() {
  const { activeJob, activeJobId, jobsLoading } = useApp();
  const stats = useAsync(() => (activeJobId ? api.stats(activeJobId) : Promise.resolve(null)), [activeJobId]);
  const cands = useAsync(() => (activeJobId ? api.candidates(activeJobId) : Promise.resolve([])), [activeJobId]);

  if (jobsLoading) return <Spinner />;
  if (!activeJob)
    return (
      <>
        <PageHeader title="Dashboard" subtitle="AI-powered resume screening and candidate ranking" />
        <EmptyState icon={<FileSearch size={24} />} title="No job descriptions yet"
          message="Create a job description and upload resumes, or load the bundled synthetic sample data to see the system working immediately."
          action={<div className="flex flex-wrap justify-center gap-3"><LoadDemoButton /><Link to="/screening" className="btn-secondary">Create a job</Link></div>} />
      </>
    );
  const s = stats.data;
  const dist = BUCKETS.map((b, i) => ({ bucket: b, count: (cands.data ?? []).filter((c) => (i === 4 ? c.matching_score >= 80 : c.matching_score >= i * 20 && c.matching_score < (i + 1) * 20)).length }));
  return (
    <div className="fade-in">
      <PageHeader title="Dashboard" subtitle={`Overview for “${activeJob.title}”`} actions={<Link to="/screening" className="btn-secondary">New screening</Link>} />
      {stats.error && <ErrorState message={stats.error} onRetry={stats.reload} />}
      {stats.loading && !s ? <Spinner /> : s && s.total_candidates === 0 ? (
        <EmptyState icon={<Users size={24} />} title="No resumes analyzed for this job" message="Upload resumes on the Resume Screening page to rank candidates against this job description."
          action={<Link to="/screening" className="btn-primary">Upload resumes</Link>} />
      ) : s && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
            <Stat icon={<Users size={16} />} label="Candidates analyzed" value={s.total_candidates} />
            <Stat icon={<Gauge size={16} />} label="Average match score" value={s.average_score.toFixed(1)} />
            <Stat icon={<Trophy size={16} />} label="Highly matched (≥70)" value={s.highly_matched} />
            <Stat icon={<ClipboardCheck size={16} />} label="Needs review (45–69)" value={s.needs_review} />
            <Stat icon={<Trophy size={16} />} label="Top candidate" value={s.top_candidate?.name ?? "—"} hint={s.top_candidate ? `Score ${s.top_candidate.matching_score}` : undefined} />
          </div>
          <div className="mt-6 grid gap-6 lg:grid-cols-5">
            <div className="card p-5 lg:col-span-3">
              <h2 className="mb-4 font-semibold text-slate-800">Score distribution</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={dist}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                    <XAxis dataKey="bucket" tick={{ fontSize: 12 }} /><YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                    <Tooltip cursor={{ fill: "#f1f5f9" }} />
                    <Bar dataKey="count" name="Candidates" radius={[4, 4, 0, 0]}>{dist.map((_, i) => <Cell key={i} fill={bucketColor[i]} />)}</Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
            <div className="card p-5 lg:col-span-2">
              <h2 className="mb-4 font-semibold text-slate-800">Top 3 candidates</h2>
              <ol className="space-y-3">
                {(cands.data ?? []).slice(0, 3).map((c) => (
                  <li key={c.id}>
                    <Link to={`/candidates/${c.id}`} className="flex items-center gap-3 rounded-lg border border-slate-100 p-3 transition-colors hover:border-indigo-200 hover:bg-indigo-50/40">
                      <span className="flex h-8 w-8 items-center justify-center rounded-full bg-indigo-600 text-sm font-semibold text-white">{c.rank}</span>
                      <div className="min-w-0 flex-1"><div className="truncate font-medium text-slate-800">{c.name}</div>
                        <div className="truncate text-xs text-slate-500">{c.matched_skills.slice(0, 4).join(", ") || "No matched skills"}</div></div>
                      <ScoreBadge score={c.matching_score} />
                    </Link>
                  </li>
                ))}
              </ol>
              <Link to="/rankings" className="mt-4 inline-block text-sm font-medium text-indigo-600 hover:underline">View all rankings →</Link>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
