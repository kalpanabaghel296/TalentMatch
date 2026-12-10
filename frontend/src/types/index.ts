export interface Job {
  id: number; title: string; description: string; required_skills: string[]; preferred_skills: string[];
  required_experience: number; required_education: string; created_at: string; candidate_count: number;
}
export interface ScoreParts { skills: number; semantic: number; experience: number; qualification: number }
export interface MissingSkills { required: string[]; preferred: string[] }
export type Category = "high" | "review" | "low";
export interface CandidateSummary {
  id: number; rank: number; name: string; email: string; resume_filename: string; experience_years: number;
  matching_score: number; category: Category; matched_skills: string[]; missing_skills: MissingSkills; score_breakdown: ScoreParts;
}
export interface SkillDetails {
  score: number; matched: string[]; partial: { skill: string; via: string; credit: number }[];
  missing_required: string[]; missing_preferred: string[];
}
export interface CandidateDetail {
  id: number; job_id: number; rank: number; total_candidates: number; name: string; email: string; phone: string;
  resume_filename: string; skills: string[]; education: { level: string; detail: string }[];
  experience: { years: number; entries: string[]; has_section: boolean };
  certifications: string[]; projects: string[]; matching_score: number; category: Category;
  score_breakdown: ScoreParts & {
    weights: ScoreParts; embedding_backend: string;
    details: { skills: SkillDetails; experience: { candidate_years: number; required_years: number; gap_years: number };
      qualification: { highest_level: string; required_level: string } };
  };
  matched_skills: string[]; missing_skills: MissingSkills; explanation: string; extracted_text: string;
}
export interface Stats {
  total_candidates: number; average_score: number; highly_matched: number; needs_review: number; top_candidate: CandidateSummary | null;
}
export interface FileResult { filename: string; status: "processed" | "duplicate" | "error"; detail: string; candidate_id: number | null }
export interface AnalyzeResult { job_id: number; processed: number; failed: number; duplicates: number; embedding_backend: string; results: FileResult[] }
export interface ExtractedSkills { required_skills: string[]; preferred_skills: string[]; required_experience: number; required_education: string }
