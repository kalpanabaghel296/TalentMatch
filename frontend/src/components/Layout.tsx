import { BarChart3, BookOpen, FileSearch, LayoutDashboard, Menu, Trophy, X } from "lucide-react";
import { useState } from "react";
import { NavLink, Outlet } from "react-router-dom";
import { useApp } from "../hooks/useApp";
import { ToastHost } from "./ui";

const nav = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard },
  { to: "/screening", label: "Resume Screening", icon: FileSearch },
  { to: "/rankings", label: "Candidate Rankings", icon: Trophy },
  { to: "/algorithm", label: "Matching Algorithm", icon: BookOpen },
];

export default function Layout() {
  const [open, setOpen] = useState(false);
  const { jobs, activeJobId, setActiveJobId } = useApp();
  const sidebar = (
    <nav className="flex h-full flex-col bg-white">
      <div className="flex items-center gap-2 px-5 py-5 text-lg font-semibold text-slate-900"><BarChart3 className="text-indigo-600" size={22} />TalentMatch</div>
      <div className="px-3">
        <label htmlFor="job-select" className="mb-1 block px-2 text-xs font-medium uppercase tracking-wide text-slate-400">Active job</label>
        <select id="job-select" className="input mb-4" value={activeJobId ?? ""} onChange={(e) => setActiveJobId(e.target.value ? Number(e.target.value) : null)}>
          {jobs.length === 0 && <option value="">No jobs yet</option>}
          {jobs.map((j) => <option key={j.id} value={j.id}>{j.title}</option>)}
        </select>
      </div>
      <ul className="space-y-1 px-3">
        {nav.map(({ to, label, icon: Icon }) => (
          <li key={to}>
            <NavLink to={to} end={to === "/"} onClick={() => setOpen(false)}
              className={({ isActive }) => `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors ${isActive ? "bg-indigo-50 text-indigo-700" : "text-slate-600 hover:bg-slate-50"}`}>
              <Icon size={18} />{label}
            </NavLink>
          </li>
        ))}
      </ul>
      <p className="mt-auto px-5 py-4 text-xs text-slate-400">Scores reflect job-description relevance, not hiring probability.</p>
    </nav>
  );
  return (
    <div className="min-h-screen lg:flex">
      <aside className="hidden w-64 shrink-0 border-r border-slate-200 lg:block">{sidebar}</aside>
      <div className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3 lg:hidden">
        <span className="flex items-center gap-2 font-semibold"><BarChart3 className="text-indigo-600" size={20} />TalentMatch</span>
        <button aria-label="Toggle menu" onClick={() => setOpen(!open)}>{open ? <X /> : <Menu />}</button>
      </div>
      {open && <div className="border-b border-slate-200 lg:hidden">{sidebar}</div>}
      <main className="mx-auto w-full max-w-7xl flex-1 p-4 sm:p-8"><Outlet /></main>
      <ToastHost />
    </div>
  );
}
