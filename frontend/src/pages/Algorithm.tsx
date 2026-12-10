import { PageHeader } from "../components/ui";

const Row = ({ k, w, d }: { k: string; w: string; d: string }) => (
  <tr><td className="px-4 py-3 font-medium text-slate-800">{k}</td><td className="px-4 py-3 text-indigo-700">{w}</td><td className="px-4 py-3 text-slate-600">{d}</td></tr>
);

export default function Algorithm() {
  return (
    <div className="fade-in max-w-4xl space-y-6">
      <PageHeader title="About the Matching Algorithm" subtitle="A transparent, explainable hybrid of rules and semantic embeddings" />
      <section className="card p-6">
        <h2 className="mb-2 font-semibold text-slate-800">Final score formula</h2>
        <p className="rounded-lg bg-slate-50 p-3 font-mono text-sm text-slate-700">Final = 0.40·Skills + 0.30·Semantic + 0.20·Experience + 0.10·Qualification</p>
        <p className="mt-2 text-sm text-slate-500">Every component is normalised to 0–100, so the final score is also 0–100.</p>
        <div className="mt-4 overflow-x-auto rounded-lg border border-slate-200"><table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase tracking-wide text-slate-500"><tr><th className="px-4 py-2">Component</th><th className="px-4 py-2">Weight</th><th className="px-4 py-2">How it is computed</th></tr></thead>
          <tbody className="divide-y divide-slate-100">
            <Row k="Technical skills" w="40%" d="Skills are extracted from the resume with a synonym taxonomy (e.g. sklearn → Scikit-learn). Required skills count 75%, preferred 25%. An exact or synonym match earns full credit; a closely related skill (e.g. PyTorch for TensorFlow) earns partial credit, never full." />
            <Row k="Semantic similarity" w="30%" d="The JD and each resume are converted to embeddings (Sentence-Transformers all-MiniLM-L6-v2). Cosine similarity measures how close their meanings are, then it is rescaled to 0–100. This rewards resumes that describe relevant work in different words." />
            <Row k="Relevant experience" w="20%" d="Years are estimated from the date ranges in the Experience section (overlaps merged). Score = min(candidate years / required years, 1) × 100." />
            <Row k="Education & qualifications" w="10%" d="Highest detected degree level compared with the minimum required. Meeting or exceeding it scores 100; each level short loses 35 points. Certifications add a small bonus." />
          </tbody></table></div>
      </section>
      <section className="card p-6 text-sm leading-relaxed text-slate-600">
        <h2 className="mb-2 font-semibold text-slate-800">How missing information is treated</h2>
        <ul className="list-disc space-y-1 pl-5">
          <li>Nothing is invented: every explanation is generated from skills, dates and degrees actually found in the resume text.</li>
          <li>If a section cannot be found, the component receives a low but non-zero “unverified” score rather than 0.</li>
          <li>If the JD states no experience or education requirement, that component is not used to penalise candidates.</li>
          <li>If the JD lists no recognisable skills, the skill component is a neutral 50.</li>
        </ul>
      </section>
      <section className="card p-6 text-sm leading-relaxed text-slate-600">
        <h2 className="mb-2 font-semibold text-slate-800">Interpreting scores</h2>
        <p><strong className="text-emerald-700">≥ 70</strong> highly matched · <strong className="text-amber-700">45–69</strong> needs human review · <strong className="text-slate-600">&lt; 45</strong> low match. The score measures <em>relevance to the job description</em>; it is not a probability of being hired.</p>
      </section>
      <section className="card border-amber-200 bg-amber-50/50 p-6 text-sm leading-relaxed text-slate-700">
        <h2 className="mb-2 font-semibold text-slate-800">Limitations</h2>
        <ul className="list-disc space-y-1 pl-5">
          <li>Skill detection is dictionary-based: skills outside the taxonomy are not recognised, and a skill merely <em>listed</em> is treated like one demonstrated with depth.</li>
          <li>Experience is estimated from date ranges; unusual date formats, gaps, or non-work activity can distort it, and relevance of each role is not weighed.</li>
          <li>Embedding similarity compares whole documents; long resumes dilute the signal and the model is trained mostly on English text.</li>
          <li>Layout-heavy or scanned PDFs may parse poorly, and scanned images are not OCR'd.</li>
          <li>Models can reflect biases present in training data. Scores should support, never replace, human judgement, and must not be the sole basis for rejecting a candidate.</li>
        </ul>
      </section>
    </div>
  );
}
