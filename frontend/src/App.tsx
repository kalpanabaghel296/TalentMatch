import { Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import Algorithm from "./pages/Algorithm";
import CandidateDetails from "./pages/CandidateDetails";
import Dashboard from "./pages/Dashboard";
import Rankings from "./pages/Rankings";
import Screening from "./pages/Screening";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="screening" element={<Screening />} />
        <Route path="rankings" element={<Rankings />} />
        <Route path="candidates/:id" element={<CandidateDetails />} />
        <Route path="algorithm" element={<Algorithm />} />
        <Route path="*" element={<div className="py-20 text-center text-slate-500">Page not found.</div>} />
      </Route>
    </Routes>
  );
}
