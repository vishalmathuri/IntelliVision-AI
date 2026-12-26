
import { Suspense, useEffect, useState } from "react";
import {
  Activity,
  AlertCircle,
  FileCheck2,
  FileText,
  RefreshCw,
  Tags,
} from "lucide-react";
import { useAuth } from "./auth";
import { AnalyticsCharts } from "./AnalyticsCharts";
import "./App.css";

const API =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

type Count = {
  name: string;
  count: number;
  percentage: number;
};

type Data = {
  overview: {
    total_documents: number;
    processed_documents: number;
    classified_documents: number;
    total_processing_jobs: number;
  };
  categories: {
    total_classified: number;
    categories: Count[];
  };
  processing: {
    total_jobs: number;
    jobs_by_status: Count[];
    documents_by_status: Count[];
  };
  uploads: {
    days: number;
    total_uploads: number;
    items: { date: string; count: number }[];
  };
  fileTypes: {
    total_documents: number;
    file_types: Count[];
  };
};

const fmt = (n: number) => new Intl.NumberFormat().format(n);

export default function App() {
  const { user, logout, apiFetch } = useAuth();

  const [data, setData] = useState<Data | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [days, setDays] = useState(30);

  async function load() {
    setLoading(true);
    setError("");

    try {
      const paths = [
        "/analytics/overview",
        "/analytics/categories",
        "/analytics/processing",
        `/analytics/uploads?days=${days}`,
        "/analytics/file-types",
      ];

      const values = await Promise.all(
        paths.map(async (path) => {
          const response = await apiFetch(API + path);

          if (!response.ok) {
            throw new Error(
              `Analytics request failed (${response.status}).`,
            );
          }

          return response.json();
        }),
      );

      setData({
        overview: values[0],
        categories: values[1],
        processing: values[2],
        uploads: values[3],
        fileTypes: values[4],
      });
    } catch (e) {
      setError(
        e instanceof Error
          ? e.message
          : "Unable to load analytics.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void load();
  }, [days, user?.id]);

  if (loading && !data) {
    return (
      <main className="page">
        <div className="loading">Loading document analytics…</div>
      </main>
    );
  }

  if (error && !data) {
    return (
      <main className="page">
        <div className="error-panel">
          <AlertCircle />
          <h2>Unable to load dashboard</h2>
          <p>{error}</p>
          <button onClick={() => void load()}>Try again</button>
        </div>
      </main>
    );
  }

  if (!data) return null;

  const cards = [
    ["Total documents", data.overview.total_documents, FileText],
    ["Processed documents", data.overview.processed_documents, FileCheck2],
    ["Classified documents", data.overview.classified_documents, Tags],
    ["Processing jobs", data.overview.total_processing_jobs, Activity],
  ] as const;

  return (
    <main className="page">
      <header className="header">
        <div>
          <div className="eyebrow">
            INTELLIVISION AI · {user?.role.toUpperCase()}
          </div>
          <h1>Document Intelligence</h1>
          <p className="subtitle">
            Analytics and insights across your document workspace.
          </p>
          <span>{user?.email}</span>
        </div>

        <div className="header-actions">
          <button
            className="refresh-button"
            onClick={() => void load()}
            disabled={loading}
          >
            <RefreshCw size={16} />
            Refresh
          </button>

          <button
            className="refresh-button"
            onClick={() => void logout()}
          >
            Sign out
          </button>
        </div>
      </header>

      {error && <div className="notice">{error}</div>}

      <section className="metrics">
        {cards.map(([title, value, Icon]) => (
          <article className="metric-card" key={title}>
            <div className="metric-top">
              <span>{title}</span>
              <Icon size={20} />
            </div>
            <strong>{fmt(value)}</strong>
          </article>
        ))}
      </section>

      <div className="panel-heading">
        <div>
          <h2>Analytics period</h2>
          <p>Choose the upload trend range.</p>
        </div>

        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
        >
          <option value={7}>7 days</option>
          <option value={30}>30 days</option>
          <option value={90}>90 days</option>
          <option value={365}>365 days</option>
        </select>
      </div>

      <Suspense fallback={<div className="loading">Loading charts…</div>}>
        <AnalyticsCharts data={data} number={fmt} />
      </Suspense>

      <footer>IntelliVision AI · Secure Document Analytics</footer>
    </main>
  );
}
