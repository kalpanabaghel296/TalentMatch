import { ArrowLeft, Award, Briefcase, GraduationCap, Mail, Phone } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { ErrorState, ScoreBadge, ScoreBar, SkillChip, Spinner } from "../components/ui";
import { categoryLabel } from "../lib";
import { useAsync } from "../hooks/useAsync";
import { api } from "../services/api";

const eduName: Record<string, string> = { diploma: "Diploma", bachelors: "Bachelor's", masters: "Master's", phd: "PhD", "": "Not specified" };

export default function CandidateDetails() {
  const { id } = useParams();
  const { data: c, error, loading, reload } = useAsync(() => api.candidate(Number(id)), [id]);
  if (loading && !c) return <Spinner label="Loading candidate…" />;
  if (error || !c) return <><Link to="/rankings" className="mb-4 inline-flex items-center gap-1 text-sm text-indigo-600"><ArrowLeft size={14} />Back to rankings</Link><ErrorState message={error ?? "Candidate not found"} onRetry={reload} /></>;
  const bd = c.score_breakdown, d = bd.details;
  const W = bd.weights;
  const reasons: string[] = [];
  reasons.push(`Ranked #${c.rank} of ${c.total_candidates} with an overall score of ${c.matching_score.toFixed(1)}.`);
  const best = ([["technical skills", bd.skills * W.skills], ["semantic similarity", bd.semantic * W.semantic], ["experience", bd.experience * W.experience], ["qualifications", bd.qualification * W.qualification]] as [string, number][]).sort((a, b) => b[1] - a[1])[0];
  reasons.push(`Largest contribution to the score: ${best[0]} (${best[1].toFixed(1)} points).`);
  if (c.missing_skills.required.length) reasons.push(`${c.missing_skills.required.length} required skill(s) not found, which lowers the skill score.`);
  if (d.experience.gap_years > 0) reasons.push(`Estimated experience is ${d.experience.gap_years} years below the requirement.`);
  return (
    <div className="fade-in space-y-6">
      <Link to="/rankings" className="inline-flex items-center gap-1 text-sm font-medium text-indigo-600 hover:underline"><ArrowLeft size={14} />Back to rankings</Link>
      <div className="card flex flex-wrap items-center justify-between gap-4 p-6">
        <div>
          <h1 className="text-2xl font-semibold text-slate-900">{c.name}</h1>
          <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1 text-sm text-slate-500">
            {c.email && <span className="inline-flex items-center gap-1"><Mail size={14} />{c.email}</span>}
            {c.phone && <span className="inline-flex items-center gap-1"><Phone size={14} />{c.phone}</span>}
            <span>{c.resume_filename}</span>
          </div>
        </div>
        <div className="text-right"><div className="text-xs uppercase tracking-wide text-slate-400">Overall match</div>
          <div className="text-4xl font-semibold text-slate-900">{c.matching_score.toFixed(1)}<span className="text-lg text-slate-400"> / 100</span></div>
          <div className="mt-1 flex items-center justify-end gap-2"><ScoreBadge score={c.matching_score} /><span className="text-xs text-slate-500">{categoryLabel[c.category]} · Rank #{c.rank}</span></div></div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card p-6"><h2 className="mb-4 font-semibold text-slate-800">Score breakdown</h2>
          <div className="space-y-4">
            <ScoreBar label="Technical skills" value={bd.skills} weight={W.skills} /><ScoreBar label="Semantic similarity" value={bd.semantic} weight={W.semantic} />
            <ScoreBar label="Relevant experience" value={bd.experience} weight={W.experience} /><ScoreBar label="Education & qualifications" value={bd.qualification} weight={W.qualification} />
          </div>
          <p className="mt-4 rounded-lg bg-slate-50 p-3 font-mono text-xs text-slate-600">{bd.skills.toFixed(1)}×0.40 + {bd.semantic.toFixed(1)}×0.30 + {bd.experience.toFixed(1)}×0.20 + {bd.qualification.toFixed(1)}×0.10 = {c.matching_score.toFixed(1)}</p>
          <p className="mt-2 text-xs text-slate-400">Semantic engine: {bd.embedding_backend}</p></section>
        <section className="card p-6"><h2 className="mb-3 font-semibold text-slate-800">Matching explanation</h2>
          <p className="text-sm leading-relaxed text-slate-700">{c.explanation}</p>
          <h3 className="mb-2 mt-5 text-sm font-semibold text-slate-800">Reasons for ranking</h3>
          <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">{reasons.map((r) => <li key={r}>{r}</li>)}</ul></section>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card p-6"><h2 className="mb-4 font-semibold text-slate-800">Skills</h2>
          <div className="space-y-4 text-sm">
            <div><div className="mb-1.5 font-medium text-slate-600">Matched ({c.matched_skills.length})</div><div className="flex flex-wrap gap-1.5">{c.matched_skills.map((s) => <SkillChip key={s} tone="good">{s}</SkillChip>)}{c.matched_skills.length === 0 && <span className="text-slate-400">None</span>}</div></div>
            {d.skills.partial.length > 0 && <div><div className="mb-1.5 font-medium text-slate-600">Partial credit (related skill)</div><div className="flex flex-wrap gap-1.5">{d.skills.partial.map((p) => <SkillChip key={p.skill} tone="info">{p.skill} ← {p.via} ({Math.round(p.credit * 100)}%)</SkillChip>)}</div></div>}
            <div><div className="mb-1.5 font-medium text-slate-600">Missing required ({c.missing_skills.required.length})</div><div className="flex flex-wrap gap-1.5">{c.missing_skills.required.map((s) => <SkillChip key={s} tone="bad">{s}</SkillChip>)}{c.missing_skills.required.length === 0 && <span className="text-emerald-600">None</span>}</div></div>
            <div><div className="mb-1.5 font-medium text-slate-600">Missing preferred ({c.missing_skills.preferred.length})</div><div className="flex flex-wrap gap-1.5">{c.missing_skills.preferred.map((s) => <SkillChip key={s}>{s}</SkillChip>)}{c.missing_skills.preferred.length === 0 && <span className="text-emerald-600">None</span>}</div></div>
            <div><div className="mb-1.5 font-medium text-slate-600">All skills detected in resume</div><div className="flex flex-wrap gap-1.5">{c.skills.map((s) => <SkillChip key={s}>{s}</SkillChip>)}</div></div>
          </div></section>
        <section className="card space-y-5 p-6 text-sm">
          <div><h2 className="mb-2 flex items-center gap-2 font-semibold text-slate-800"><Briefcase size={16} />Relevant experience</h2>
            <p className="text-slate-600">Estimated <strong>{d.experience.candidate_years} yrs</strong> vs required <strong>{d.experience.required_years} yrs</strong>{d.experience.gap_years > 0 ? <span className="text-amber-700"> (gap {d.experience.gap_years} yrs)</span> : <span className="text-emerald-700"> (requirement met)</span>}</p>
            {c.experience.entries.length > 0 ? <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-600">{c.experience.entries.slice(0, 8).map((e, i) => <li key={i}>{e}</li>)}</ul> : <p className="mt-2 text-slate-400">No experience section detected in the resume.</p>}</div>
          <div><h2 className="mb-2 flex items-center gap-2 font-semibold text-slate-800"><GraduationCap size={16} />Education &amp; qualifications</h2>
            <p className="text-slate-500">Required: {eduName[d.qualification.required_level]} · Detected: {eduName[d.qualification.highest_level]}</p>
            {c.education.length > 0 ? <ul className="mt-2 list-disc space-y-1 pl-5 text-slate-600">{c.education.map((e, i) => <li key={i}>{e.detail}</li>)}</ul> : <p className="mt-2 text-slate-400">No education found.</p>}</div>
          {(c.certifications.length > 0 || c.projects.length > 0) && <div><h2 className="mb-2 flex items-center gap-2 font-semibold text-slate-800"><Award size={16} />Certifications &amp; projects</h2>
            <ul className="list-disc space-y-1 pl-5 text-slate-600">{[...c.certifications, ...c.projects].map((e, i) => <li key={i}>{e}</li>)}</ul></div>}
        </section>
      </div>

      <section className="card p-6"><h2 className="mb-3 font-semibold text-slate-800">Resume text preview</h2>
        <pre className="max-h-80 overflow-auto whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-xs leading-relaxed text-slate-600">{c.extracted_text}</pre></section>
    </div>
  );
}
