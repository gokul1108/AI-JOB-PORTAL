import { useState } from "react";
import { api } from "../api";
import { Alert, Spinner } from "../components/ui.jsx";

const DEFAULT_OBJECTIVE =
  "Create a GitHub Actions pipeline for FastAPI deployment to EKS";

const EXAMPLE_PROMPTS = [
  "Deploy screening-service to AWS EKS",
  "Generate GitHub Actions workflow for auth-service",
  "Create Kubernetes deployment for interview-service",
  "Generate deployment pipeline for jobs-service",
  "Create Helm chart template for screening-service",
];

function downloadText(filename, text) {
  const blob = new Blob([text || ""], { type: "text/plain;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

function ArtifactCard({ title, value, filename, onCopy }) {
  return (
    <section className="card overflow-hidden">
      <div className="flex flex-col gap-3 border-b border-white/10 p-4 sm:flex-row sm:items-center sm:justify-between">
        <h2 className="text-base font-semibold text-white">{title}</h2>
        <div className="flex gap-2">
          <button
            type="button"
            className="btn-ghost px-3 py-2 text-xs"
            onClick={() => onCopy(value)}
            disabled={!value}
          >
            Copy
          </button>
          <button
            type="button"
            className="btn-ghost px-3 py-2 text-xs"
            onClick={() => downloadText(filename, value)}
            disabled={!value}
          >
            Download
          </button>
        </div>
      </div>
      <pre className="max-h-[28rem] overflow-auto p-4 text-xs leading-relaxed text-slate-200">
        <code>{value || "No output generated yet."}</code>
      </pre>
    </section>
  );
}

function ListCard({ title, items, emptyText, tone = "slate" }) {
  const toneClass =
    tone === "error"
      ? "border-rose-400/20 bg-rose-500/5 text-rose-200"
      : "border-white/10 bg-white/[0.03] text-slate-300";

  return (
    <section className="card p-5">
      <h2 className="text-base font-semibold text-white">{title}</h2>
      <div className="mt-4 space-y-2">
        {items?.length ? (
          items.map((item, index) => (
            <div key={`${item}-${index}`} className={`rounded-lg border px-3 py-2 text-sm ${toneClass}`}>
              {item}
            </div>
          ))
        ) : (
          <p className="text-sm text-slate-500">{emptyText}</p>
        )}
      </div>
    </section>
  );
}

export default function DevOpsAgent() {
  const [objective, setObjective] = useState(DEFAULT_OBJECTIVE);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState("");

  async function copyText(text) {
    if (!text) return;
    try {
      await navigator.clipboard.writeText(text);
      setCopied("Copied to clipboard.");
      window.setTimeout(() => setCopied(""), 1800);
    } catch {
      setError("Could not copy to clipboard.");
    }
  }

  async function onSubmit(e) {
    e.preventDefault();
    const trimmed = objective.trim();
    if (!trimmed) {
      setError("Enter a deployment request before generating artifacts.");
      return;
    }

    setBusy(true);
    setError("");
    setCopied("");
    try {
      const data = await api.post("/devops/runs", { objective: trimmed });
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="heading text-3xl font-bold text-white">
            HireVoice Deployment Assistant
          </h1>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
            Generate deployment artifacts for HireVoice microservices including GitHub Actions
            workflows, Dockerfiles, Kubernetes manifests, Helm templates, and future deployment
            automation assets.
          </p>
        </div>
        {busy && <Spinner label="Generating artifacts..." />}
      </div>

      <form onSubmit={onSubmit} className="card mt-6 p-5">
        <div className="mb-5">
          <p className="label">Example prompts</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLE_PROMPTS.map((prompt) => (
              <button
                key={prompt}
                type="button"
                className="rounded-lg border border-white/10 bg-white/[0.04] px-3 py-2 text-left text-xs font-medium text-slate-300 transition hover:border-brand-400/40 hover:bg-brand-400/10 hover:text-brand-200 disabled:cursor-not-allowed disabled:opacity-50"
                onClick={() => setObjective(prompt)}
                disabled={busy}
              >
                {prompt}
              </button>
            ))}
          </div>
        </div>

        <label className="label" htmlFor="devops-objective">
          Deployment request
        </label>
        <textarea
          id="devops-objective"
          className="input min-h-44 resize-y text-sm leading-relaxed"
          value={objective}
          onChange={(e) => setObjective(e.target.value)}
          placeholder="Create a GitHub Actions pipeline for FastAPI deployment to EKS"
          disabled={busy}
        />
        <div className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-h-5">
            {copied && <p className="text-sm text-brand-300">{copied}</p>}
          </div>
          <button type="submit" className="btn-primary w-full sm:w-auto" disabled={busy}>
            {busy ? "Generating..." : "Generate"}
          </button>
        </div>
      </form>

      <div className="mt-5 space-y-4">
        {error && <Alert tone="error">{error}</Alert>}
      </div>

      {result && (
        <div className="mt-6 grid gap-5">
          <ArtifactCard
            title="Generated GitHub Actions Pipeline"
            value={result.pipeline_yaml}
            filename="pipeline.yaml"
            onCopy={copyText}
          />
          <ArtifactCard
            title="Generated Dockerfile"
            value={result.dockerfile}
            filename="Dockerfile"
            onCopy={copyText}
          />
          <ArtifactCard
            title="Generated Kubernetes Deployment YAML"
            value={result.deployment_yaml}
            filename="deployment.yaml"
            onCopy={copyText}
          />

          <div className="grid gap-5 lg:grid-cols-2">
            <ListCard
              title="Security Notes"
              items={result.security_notes}
              emptyText="No security notes returned."
            />
            <ListCard
              title="Validation Errors"
              items={result.validation_errors}
              emptyText="No validation errors."
              tone="error"
            />
          </div>
        </div>
      )}
    </div>
  );
}
