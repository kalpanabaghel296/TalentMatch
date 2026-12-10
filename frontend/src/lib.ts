import type { Category } from "./types";

export const categoryOf = (score: number): Category => (score >= 70 ? "high" : score >= 45 ? "review" : "low");
export const categoryLabel: Record<Category, string> = { high: "Highly matched", review: "Needs review", low: "Low match" };
export const categoryStyle: Record<Category, string> = {
  high: "bg-emerald-50 text-emerald-700 ring-emerald-600/20",
  review: "bg-amber-50 text-amber-700 ring-amber-600/20",
  low: "bg-slate-100 text-slate-600 ring-slate-500/20",
};
export const barColor: Record<Category, string> = { high: "bg-emerald-500", review: "bg-amber-500", low: "bg-slate-400" };
