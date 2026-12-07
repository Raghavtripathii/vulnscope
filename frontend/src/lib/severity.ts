export type Severity = "critical" | "high" | "medium" | "low";

const RANK: Record<Severity, number> = { critical: 4, high: 3, medium: 2, low: 1 };

export function normaliseSeverity(value: string | null | undefined): Severity | null {
  const v = (value ?? "").toLowerCase();
  if (v === "critical" || v === "high" || v === "medium" || v === "low") return v;
  return null;
}

export function worst(a: Severity | null, b: Severity | null): Severity | null {
  if (!a) return b;
  if (!b) return a;
  return RANK[a] >= RANK[b] ? a : b;
}

export function severityLabel(s: Severity): string {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
