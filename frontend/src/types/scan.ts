export type Language = "python" | "javascript";

export interface ScanRequest {
  code: string;
  language: Language;
  filename?: string;
}

export interface Finding {
  detector: string;
  rule_id: string | null;
  vulnerability_type: string;
  severity: string;
  line_number: number | null;
  message: string;
  code_snippet: string | null;
}

// Second opinion from the ML models. Only present when the backend has ML turned on.
export interface MlAssessment {
  lr_probability: number;
  codebert_probability: number;
  hybrid_score: number;
  hybrid_flag: boolean;
  experimental: boolean;
}

export interface ScanResponse {
  scan_id: number;
  language: string;
  findings: Finding[];
  detectors: Record<string, string>;
  complete: boolean;
  ml?: MlAssessment | null;
}