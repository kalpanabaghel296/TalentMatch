import type { AnalyzeResult, CandidateDetail, CandidateSummary, ExtractedSkills, Job, Stats } from "../types";

const BASE = import.meta.env.VITE_API_URL ?? "";

export class ApiError extends Error {
  constructor(message: string, public status: number) { super(message); }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, init);
  } catch {
    throw new ApiError("Cannot reach the server. Is the backend running on port 8000?", 0);
  }
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      const d = body.detail;
      msg = typeof d === "string" ? d : Array.isArray(d) ? d.map((e: { msg: string }) => e.msg.replace(/^Value error, /, "")).join("; ") : msg;
    } catch { /* non-JSON error body */ }
    throw new ApiError(msg, res.status);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

const json = (body: unknown): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export const api = {
  health: () => request<{ status: string; embedding_backend: string }>("/api/health"),
  listJobs: () => request<Job[]>("/api/jobs"),
  createJob: (body: { title: string; description: string; required_skills: string[]; preferred_skills: string[]; required_experience: number; required_education: string }) =>
    request<Job>("/api/jobs", json(body)),
  deleteJob: (id: number) => request<void>(`/api/jobs/${id}`, { method: "DELETE" }),
  extractSkills: (text: string) => request<ExtractedSkills>("/api/jobs/extract-skills", json({ text })),
  parseJdFile: (file: File) => { const f = new FormData(); f.append("file", file); return request<{ text: string }>("/api/jobs/parse-file", { method: "POST", body: f }); },
  analyze: (jobId: number, files: File[]) => { const f = new FormData(); files.forEach((x) => f.append("files", x)); return request<AnalyzeResult>(`/api/jobs/${jobId}/analyze`, { method: "POST", body: f }); },
  candidates: (jobId: number) => request<CandidateSummary[]>(`/api/jobs/${jobId}/candidates`),
  stats: (jobId: number) => request<Stats>(`/api/jobs/${jobId}/stats`),
  candidate: (id: number) => request<CandidateDetail>(`/api/candidates/${id}`),
  loadDemo: (jd: string) => request<AnalyzeResult>(`/api/demo/load?jd=${encodeURIComponent(jd)}`, { method: "POST" }),
  exportUrl: (jobId: number) => `${BASE}/api/jobs/${jobId}/export`,
};
