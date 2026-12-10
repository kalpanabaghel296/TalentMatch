import { ArrowDown, ArrowUp, ChevronLeft, ChevronRight, Download, Search, Trophy } from "lucide-react";
import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { EmptyState, ErrorState, PageHeader, ScoreBadge, SkillChip, Spinner } from "../components/ui";
import { useApp } from "../hooks/useApp";
import { useAsync } from "../hooks/useAsync";
import { api } from "../services/api";
import type { CandidateSummary } from "../types";

type SortKey = "rank" | "name" | "experience_years" | "matching_score";
const PAGE = 8;

export default function Rankings() {
  const { activeJob, activeJobId, jobsLoading } = useApp();
  const { data, error, loading, reload } = useAsync(() => (activeJobId ? api.candidates(activeJobId) : Promise.resolve([] as CandidateSummary[])), [activeJobId]);
  const [q, setQ] = useState("");
  const [min, setMin] = useState(0);
  const [max, setMax] = useState(100);
  const [skill, setSkill] = useState("");
  const [sort, setSort] = useState<{ key: SortKey; dir: 1 | -1 }>({ key: "matching_score", dir: -1 });
  const [page, setPage] = useState(0);

  const allSkills = useMemo(() => Array.from(new Set((data ?? []).flatMap((c) => c.matched_skills))).sort(), [data]);
  const rows = useMemo(() => {
    const f = (data ?? []).filter((c) => c.name.toLowerCase().includes(q.toLowerCase()) && c.matching_score >= min && c.matching_score <= max && (!skill || c.matched_skills.includes(skill)));
    return [...f].sort((a, b) => {
      const av = a[sort.key], bv = b[sort.key];
      return (typeof av === "string" ? av.localeCompare(bv as string) : (av as number) - (bv as number)) * sort.dir || a.rank - b.rank;
    });
  }, [data, q, min, max, skill, sort]);
  const pages = Math.max(1, Math.ceil(rows.length / PAGE));
  const cur = Math.min(page, pages - 1);
  const shown = rows.slice(cur * PAGE, cur * PAGE + PAGE);
  const toggle = (key: SortKey) => setSort((s) => (s.key === key ? { key, dir: (s.dir * -1) as 1 | -1 } : { key, dir: key === "name" || key === "rank" ? 1 : -1 }));
  const Th = ({ k, children, className = "" }: { k?: SortKey; children: React.ReactNode; className?: string }) => (
    <th scope="col" className={`px-4 py-3 text-left text-xs font-semibold uppercase tracking-wide text-slate-500 ${className}`} aria-sort={k && sort.key === k ? (sort.dir === 1 ? "ascending" : "descending") : undefined}>
      {k ? <button className="inline-flex items-center gap-1 uppercase hover:text-slate-800" onClick={() => toggle(k)}>{children}{sort.key === k && (sort.dir === 1 ? <ArrowUp size={12} /> : <ArrowDown size={12} />)}</button> : children}
    </th>);

  if (jobsLoading || (loading && !data)) return <Spinner />;
  if (!activeJob) return <EmptyState icon={<Trophy size={24} />} title="No job selected" message="Create a job on the Resume Screening page first." action={<Link to="/screening" className="btn-primary">Go to screening</Link>} />;
  return (
    <div className="fade-in">
      <PageHeader title="Candidate Rankings" subtitle={`Ranked against “${activeJob.title}”`}
        actions={<a className={`btn-secondary ${!data?.length ? "pointer-events-none opacity-50" : ""}`} href={api.exportUrl(activeJob.id)} download><Download size={16} />Export CSV</a>} />
      {error && <ErrorState message={error} onRetry={reload} />}
      {data && data.length === 0 ? (
        <EmptyState icon={<Trophy size={24} />} title="No candidates yet" message="Upload resumes for this job to see them ranked here." action={<Link to="/screening" className="btn-primary">Upload resumes</Link>} />
      ) : data && (
        <>
          <div className="mb-4 grid gap-3 md:grid-cols-4">
            <div className="relative md:col-span-1"><Search size={16} className="absolute left-3 top-2.5 text-slate-400" />
              <input className="input pl-9" placeholder="Search by name…" value={q} onChange={(e) => { setQ(e.target.value); setPage(0); }} aria-label="Search by name" /></div>
            <select className="input" value={skill} onChange={(e) => { setSkill(e.target.value); setPage(0); }} aria-label="Filter by matched skill">
              <option value="">All matched skills</option>{allSkills.map((s) => <option key={s}>{s}</option>)}</select>
            <div className="flex items-center gap-2 md:col-span-2 text-sm text-slate-500">Score
              <input type="number" min={0} max={100} className="input w-20" value={min} onChange={(e) => { setMin(Number(e.target.value)); setPage(0); }} aria-label="Minimum score" />to
              <input type="number" min={0} max={100} className="input w-20" value={max} onChange={(e) => { setMax(Number(e.target.value)); setPage(0); }} aria-label="Maximum score" />
              {(q || skill || min > 0 || max < 100) && <button className="ml-auto text-indigo-600 hover:underline" onClick={() => { setQ(""); setSkill(""); setMin(0); setMax(100); }}>Clear</button>}</div>
          </div>
          <div className="card overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-200 text-sm">
              <thead className="bg-slate-50"><tr>
                <Th k="rank">Rank</Th><Th k="name">Candidate</Th><Th k="experience_years">Experience</Th><Th k="matching_score">Match score</Th>
                <Th>Matched skills</Th><Th>Missing required</Th><Th className="text-right">Details</Th></tr></thead>
              <tbody className="divide-y divide-slate-100">
                {shown.map((c) => (
                  <tr key={c.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-semibold text-slate-700">#{c.rank}</td>
                    <td className="px-4 py-3"><div className="font-medium text-slate-900">{c.name}</div><div className="text-xs text-slate-400">{c.email || c.resume_filename}</div></td>
                    <td className="whitespace-nowrap px-4 py-3 text-slate-600">{c.experience_years} yrs</td>
                    <td className="px-4 py-3"><ScoreBadge score={c.matching_score} /></td>
                    <td className="px-4 py-3"><div className="flex max-w-[260px] flex-wrap gap-1">{c.matched_skills.slice(0, 4).map((s) => <SkillChip key={s} tone="good">{s}</SkillChip>)}
                      {c.matched_skills.length > 4 && <span className="text-xs text-slate-400">+{c.matched_skills.length - 4}</span>}{c.matched_skills.length === 0 && <span className="text-xs text-slate-400">None</span>}</div></td>
                    <td className="px-4 py-3"><div className="flex max-w-[220px] flex-wrap gap-1">{c.missing_skills.required.slice(0, 3).map((s) => <SkillChip key={s} tone="bad">{s}</SkillChip>)}
                      {c.missing_skills.required.length > 3 && <span className="text-xs text-slate-400">+{c.missing_skills.required.length - 3}</span>}{c.missing_skills.required.length === 0 && <span className="text-xs text-emerald-600">None</span>}</div></td>
                    <td className="px-4 py-3 text-right"><Link className="btn-secondary px-3 py-1.5" to={`/candidates/${c.id}`}>View details</Link></td>
                  </tr>))}
                {shown.length === 0 && <tr><td colSpan={7} className="px-4 py-10 text-center text-slate-500">No candidates match the current filters.</td></tr>}
              </tbody>
            </table>
          </div>
          <div className="mt-3 flex items-center justify-between text-sm text-slate-500">
            <span>{rows.length} of {data.length} candidates</span>
            <div className="flex items-center gap-2">
              <button className="btn-secondary px-2 py-1" disabled={cur === 0} onClick={() => setPage(cur - 1)} aria-label="Previous page"><ChevronLeft size={16} /></button>
              Page {cur + 1} / {pages}
              <button className="btn-secondary px-2 py-1" disabled={cur >= pages - 1} onClick={() => setPage(cur + 1)} aria-label="Next page"><ChevronRight size={16} /></button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
