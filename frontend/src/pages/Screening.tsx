import { CheckCircle2, CopyX, FileText, Loader2, Plus, UploadCloud, Wand2, XCircle } from "lucide-react";
import { useRef, useState, type DragEvent } from "react";
import { useNavigate } from "react-router-dom";
import { PageHeader, SkillChip } from "../components/ui";
import { useApp } from "../hooks/useApp";
import { api } from "../services/api";
import type { AnalyzeResult } from "../types";
import { LoadDemoButton } from "./Dashboard";

const MAX_MB = 5;
const okType = (f: File) => /\.(pdf|docx)$/i.test(f.name);

function SkillEditor({ title, skills, onChange, tone }: { title: string; skills: string[]; onChange: (s: string[]) => void; tone: "info" | "neutral" }) {
  const [draft, setDraft] = useState("");
  const add = () => { const v = draft.trim(); if (v && !skills.some((s) => s.toLowerCase() === v.toLowerCase())) onChange([...skills, v]); setDraft(""); };
  return (
    <div>
      <div className="mb-2 text-sm font-medium text-slate-700">{title} <span className="text-slate-400">({skills.length})</span></div>
      <div className="mb-2 flex min-h-[2rem] flex-wrap gap-1.5">
        {skills.length === 0 && <span className="text-xs text-slate-400">None</span>}
        {skills.map((s) => <SkillChip key={s} tone={tone} onRemove={() => onChange(skills.filter((x) => x !== s))}>{s}</SkillChip>)}
      </div>
      <div className="flex gap-2">
        <input className="input" placeholder="Add skill…" value={draft} onChange={(e) => setDraft(e.target.value)} onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), add())} aria-label={`Add ${title}`} />
        <button type="button" className="btn-secondary" onClick={add} aria-label="Add skill"><Plus size={16} /></button>
      </div>
    </div>
  );
}

export default function Screening() {
  const { activeJob, activeJobId, refreshJobs, setActiveJobId, notify } = useApp();
  const nav = useNavigate();
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [req, setReq] = useState<string[]>([]);
  const [pref, setPref] = useState<string[]>([]);
  const [years, setYears] = useState(0);
  const [edu, setEdu] = useState("");
  const [extracted, setExtracted] = useState(false);
  const [busy, setBusy] = useState<"" | "extract" | "save" | "upload" | "analyze">("");
  const [files, setFiles] = useState<File[]>([]);
  const [drag, setDrag] = useState(false);
  const [result, setResult] = useState<AnalyzeResult | null>(null);
  const jdFile = useRef<HTMLInputElement>(null);
  const words = desc.trim().split(/\s+/).filter(Boolean).length;

  const extract = async () => {
    setBusy("extract");
    try {
      const r = await api.extractSkills(desc);
      setReq(r.required_skills); setPref(r.preferred_skills); setYears(r.required_experience); setEdu(r.required_education); setExtracted(true);
      notify("success", `Extracted ${r.required_skills.length} required and ${r.preferred_skills.length} preferred skills.`);
    } catch (e) { notify("error", (e as Error).message); } finally { setBusy(""); }
  };
  const uploadJd = async (f?: File) => {
    if (!f) return;
    setBusy("upload");
    try { const r = await api.parseJdFile(f); setDesc(r.text); if (!title) setTitle(f.name.replace(/\.(pdf|docx)$/i, "").replace(/[_-]+/g, " ")); setExtracted(false); notify("success", "Job description text loaded."); }
    catch (e) { notify("error", (e as Error).message); } finally { setBusy(""); if (jdFile.current) jdFile.current.value = ""; }
  };
  const saveJob = async () => {
    setBusy("save");
    try {
      const j = await api.createJob({ title, description: desc, required_skills: req, preferred_skills: pref, required_experience: years, required_education: edu });
      await refreshJobs(); setActiveJobId(j.id); setFiles([]); setResult(null);
      notify("success", `Job “${j.title}” saved. Now upload resumes.`);
    } catch (e) { notify("error", (e as Error).message); } finally { setBusy(""); }
  };

  const addFiles = (list: FileList | File[]) => {
    const next = [...files]; const rejected: string[] = [];
    for (const f of Array.from(list)) {
      if (!okType(f)) rejected.push(`${f.name}: only PDF and DOCX are supported`);
      else if (f.size > MAX_MB * 1024 * 1024) rejected.push(`${f.name}: larger than ${MAX_MB} MB`);
      else if (next.some((x) => x.name === f.name && x.size === f.size && x.lastModified === f.lastModified)) rejected.push(`${f.name}: already added`);
      else next.push(f);
    }
    setFiles(next); setResult(null);
    if (rejected.length) notify("error", rejected.slice(0, 3).join("\n") + (rejected.length > 3 ? ` (+${rejected.length - 3} more)` : ""));
  };
  const onDrop = (e: DragEvent) => { e.preventDefault(); setDrag(false); addFiles(e.dataTransfer.files); };

  const analyze = async () => {
    if (!activeJobId) return;
    setBusy("analyze");
    try {
      const r = await api.analyze(activeJobId, files); setResult(r); setFiles([]); await refreshJobs();
      notify(r.failed || r.duplicates ? "info" : "success", `${r.processed} analyzed, ${r.failed} failed, ${r.duplicates} duplicate.`);
    } catch (e) { notify("error", (e as Error).message); } finally { setBusy(""); }
  };

  return (
    <div className="fade-in space-y-6">
      <PageHeader title="Resume Screening" subtitle="1. Define the job  →  2. Upload resumes  →  3. Review ranked candidates" actions={<LoadDemoButton label="Try with sample data" />} />

      <section className="card p-6">
        <h2 className="mb-4 font-semibold text-slate-800">1. Job description</h2>
        <div className="grid gap-4">
          <div><label htmlFor="jt" className="mb-1 block text-sm font-medium text-slate-700">Job title</label>
            <input id="jt" className="input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Machine Learning Engineer" maxLength={200} /></div>
          <div>
            <div className="mb-1 flex items-center justify-between"><label htmlFor="jd" className="text-sm font-medium text-slate-700">Description</label>
              <button type="button" className="text-sm font-medium text-indigo-600 hover:underline" onClick={() => jdFile.current?.click()} disabled={busy === "upload"}>{busy === "upload" ? "Reading…" : "Upload PDF / DOCX"}</button>
              <input ref={jdFile} type="file" accept=".pdf,.docx" hidden onChange={(e) => uploadJd(e.target.files?.[0])} aria-label="Upload job description file" /></div>
            <textarea id="jd" className="input min-h-[180px] font-mono text-[13px]" value={desc} onChange={(e) => { setDesc(e.target.value); setExtracted(false); }} placeholder="Paste the full job description here (use headings like “Requirements” and “Nice to have” for best required/preferred detection)…" />
            <div className={`mt-1 text-xs ${words >= 15 ? "text-slate-400" : "text-amber-600"}`}>{words} words{words < 15 && " — at least 15 required"}</div>
          </div>
          <div><button className="btn-secondary" onClick={extract} disabled={words < 15 || busy === "extract"}>{busy === "extract" ? <Loader2 size={16} className="animate-spin" /> : <Wand2 size={16} />}Extract skills &amp; requirements</button></div>
        </div>
        {extracted && (
          <div className="fade-in mt-6 space-y-5 border-t border-slate-100 pt-5">
            <p className="text-sm text-slate-500">Review the extracted requirements. Remove or add skills — these drive the skill score.</p>
            <div className="grid gap-6 md:grid-cols-2">
              <SkillEditor title="Required skills" skills={req} onChange={setReq} tone="info" />
              <SkillEditor title="Preferred skills" skills={pref} onChange={setPref} tone="neutral" />
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <div><label htmlFor="yrs" className="mb-1 block text-sm font-medium text-slate-700">Required experience (years)</label>
                <input id="yrs" type="number" min={0} max={40} step={0.5} className="input" value={years} onChange={(e) => setYears(Math.max(0, Number(e.target.value) || 0))} /></div>
              <div><label htmlFor="edu" className="mb-1 block text-sm font-medium text-slate-700">Minimum education</label>
                <select id="edu" className="input" value={edu} onChange={(e) => setEdu(e.target.value)}>
                  <option value="">Not specified</option><option value="diploma">Diploma</option><option value="bachelors">Bachelor's</option><option value="masters">Master's</option><option value="phd">PhD</option></select></div>
            </div>
            <button className="btn-primary" onClick={saveJob} disabled={!title.trim() || busy === "save"}>{busy === "save" && <Loader2 size={16} className="animate-spin" />}Save job description</button>
          </div>
        )}
      </section>

      <section className="card p-6">
        <h2 className="mb-1 font-semibold text-slate-800">2. Upload resumes</h2>
        <p className="mb-4 text-sm text-slate-500">{activeJob ? <>Resumes will be scored against <strong className="text-slate-700">{activeJob.title}</strong>.</> : "Save a job description first (or load sample data)."}</p>
        <div onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)} onDrop={onDrop}
          className={`flex flex-col items-center rounded-xl border-2 border-dashed px-6 py-10 text-center transition-colors ${drag ? "border-indigo-500 bg-indigo-50" : "border-slate-300 bg-slate-50"} ${!activeJob ? "opacity-50" : ""}`}>
          <UploadCloud className="mb-2 text-indigo-500" size={32} />
          <p className="text-sm text-slate-600">Drag &amp; drop PDF or DOCX resumes here, or</p>
          <label className={`btn-secondary mt-3 ${!activeJob ? "pointer-events-none" : "cursor-pointer"}`}>Browse files
            <input type="file" multiple accept=".pdf,.docx" hidden disabled={!activeJob} aria-label="Upload resumes" onChange={(e) => { if (e.target.files) addFiles(e.target.files); e.target.value = ""; }} /></label>
          <p className="mt-2 text-xs text-slate-400">Up to 50 files per batch · {MAX_MB} MB each</p>
        </div>

        {(files.length > 0 || result) && (
          <ul className="mt-5 divide-y divide-slate-100 rounded-lg border border-slate-200" aria-label="Files">
            {files.map((f) => (
              <li key={f.name + f.lastModified} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                <FileText size={16} className="text-slate-400" /><span className="flex-1 truncate">{f.name}</span><span className="text-xs text-slate-400">{(f.size / 1024).toFixed(0)} KB</span>
                {busy === "analyze" ? <span className="flex items-center gap-1 text-xs text-indigo-600"><Loader2 size={14} className="animate-spin" />Processing</span>
                  : <><span className="text-xs text-slate-500">Ready</span><button aria-label={`Remove ${f.name}`} className="text-slate-400 hover:text-red-600" onClick={() => setFiles(files.filter((x) => x !== f))}><XCircle size={16} /></button></>}
              </li>))}
            {result?.results.map((r) => (
              <li key={r.filename} className="flex items-center gap-3 px-4 py-2.5 text-sm">
                {r.status === "processed" ? <CheckCircle2 size={16} className="text-emerald-600" /> : r.status === "duplicate" ? <CopyX size={16} className="text-amber-600" /> : <XCircle size={16} className="text-red-600" />}
                <span className="flex-1 truncate">{r.filename}</span>
                <span className={`text-xs ${r.status === "processed" ? "text-emerald-700" : r.status === "duplicate" ? "text-amber-700" : "text-red-700"}`}>{r.status === "processed" ? "Analyzed" : r.detail}</span>
              </li>))}
          </ul>
        )}
        <div className="mt-5 flex flex-wrap items-center gap-3">
          <button className="btn-primary" disabled={!activeJobId || files.length === 0 || busy === "analyze"} onClick={analyze}>
            {busy === "analyze" ? <><Loader2 size={16} className="animate-spin" />Analyzing {files.length} resumes…</> : `Analyze ${files.length || ""} resume${files.length === 1 ? "" : "s"}`}</button>
          {result && result.processed > 0 && <button className="btn-secondary" onClick={() => nav("/rankings")}>View rankings →</button>}
          {result && <span className="text-xs text-slate-400">Similarity engine: {result.embedding_backend}</span>}
        </div>
      </section>
    </div>
  );
}
