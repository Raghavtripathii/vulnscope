import type { MlAssessment } from "@/types/scan";

interface MlOpinionProps {
  ml: MlAssessment;
}

function pct(value: number): string {
  return `${Math.round(value * 100)}%`;
}

export default function MlOpinion({ ml }: MlOpinionProps) {
  return (
    <div className="rounded-lg border border-neutral-700 bg-neutral-900 p-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">ML second opinion</h2>
        <span className="rounded bg-purple-900 px-2 py-0.5 text-xs font-semibold uppercase text-purple-200">
          Experimental
        </span>
      </div>

      <p className="mt-2 font-medium">
        {ml.hybrid_flag
          ? "The ML models think this code may be vulnerable."
          : "The ML models did not flag this code."}
      </p>

      <dl className="mt-3 grid grid-cols-3 gap-3 text-sm">
        <div>
          <dt className="text-neutral-400">Logistic regression</dt>
          <dd className="text-lg font-semibold">{pct(ml.lr_probability)}</dd>
        </div>
        <div>
          <dt className="text-neutral-400">CodeBERT</dt>
          <dd className="text-lg font-semibold">{pct(ml.codebert_probability)}</dd>
        </div>
        <div>
          <dt className="text-neutral-400">Combined</dt>
          <dd className="text-lg font-semibold">{pct(ml.hybrid_score)}</dd>
        </div>
      </dl>

      <p className="mt-3 text-xs text-neutral-400">
        These models were trained on simple example code, so they can be wrong on real-world code.
        Treat this as a hint only. The issues found by the detectors above are the reliable part.
      </p>
    </div>
  );
}