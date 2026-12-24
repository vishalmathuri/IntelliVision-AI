import { useEffect, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  Activity,
  AlertCircle,
  BarChart3,
  FileCheck2,
  FileText,
  RefreshCw,
  Tags,
} from "lucide-react";
import "./App.css";

const API = import.meta.env.VITE_API_BASE_URL ??
  "http://localhost:8000/api/v1";

type Overview = {
  total_documents: number;
  processed_documents: number;
  classified_documents: number;
  total_processing_jobs: number;
};

type CountItem = {
  name: string;
  count: number;
  percentage: number;
};

type Categories = {
  total_classified: number;
  categories: CountItem[];
};

type Processing = {
  total_jobs: number;
  jobs_by_status: CountItem[];
  documents_by_status: CountItem[];
};

type Uploads = {
  days: number;
  total_uploads: number;
  items: { date: string; count: number }[];
};

type FileTypes = {
  total_documents: number;
  file_types: CountItem[];
};

type DashboardData = {
  overview: Overview;
  categories: Categories;
  processing: Processing;
  uploads: Uploads;
  fileTypes: FileTypes;
};

const number = (value: number) =>
  new Intl.NumberFormat().format(value);

function App() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [days, setDays] = useState(30);

  async function loadDashboard() {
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

      const responses = await Promise.all(
        paths.map(async (path) => {
          const response = await fetch(`${API}${path}`);

          if (!response.ok) {
            throw new Error(
              `Analytics API failed (${response.status}) at ${path}`,
            );
          }

          return response.json();
        }),
      );

      setData({
        overview: responses[0],
        categories: responses[1],
        processing: responses[2],
        uploads: responses[3],
        fileTypes: responses[4],
      });
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load analytics.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadDashboard();
  }, [days]);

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
          <AlertCircle size={28} />
          <h2>Unable to load dashboard</h2>
          <p>{error}</p>
          <button onClick={() => void loadDashboard()}>
            Try again
          </button>
        </div>
      </main>
    );
  }

  if (!data) return null;

  const cards = [
    {
      title: "Total documents",
      value: data.overview.total_documents,
      icon: FileText,
    },
    {
      title: "Processed documents",
      value: data.overview.processed_documents,
      icon: FileCheck2,
    },
    {
      title: "Classified documents",
      value: data.overview.classified_documents,
      icon: Tags,
    },
    {
      title: "Processing jobs",
      value: data.overview.total_processing_jobs,
      icon: Activity,
    },
  ];

  return (
    <main className="page">
      <header className="header">
        <div>
          <div className="eyebrow">INTELLIVISION AI</div>
          <h1>Document Intelligence</h1>
          <p className="subtitle">
            Analytics and insights across your document workspace.
          </p>
        </div>

        <button
          className="refresh-button"
          onClick={() => void loadDashboard()}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </header>

      {error && <div className="notice">{error}</div>}

      <section className="metrics">
        {cards.map((card) => {
          const Icon = card.icon;

          return (
            <article className="metric-card" key={card.title}>
              <div className="metric-top">
                <span>{card.title}</span>
                <Icon size={20} />
              </div>
              <strong>{number(card.value)}</strong>
            </article>
          );
        })}
      </section>

      <section className="charts-grid">
        <article className="panel wide">
          <div className="panel-heading">
            <div>
              <h2>Upload activity</h2>
              <p>Daily document uploads</p>
            </div>

            <select
              value={days}
              onChange={(event) => setDays(Number(event.target.value))}
              aria-label="Upload trend period"
            >
              <option value={7}>Last 7 days</option>
              <option value={30}>Last 30 days</option>
              <option value={90}>Last 90 days</option>
              <option value={365}>Last 365 days</option>
            </select>
          </div>

          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={data.uploads.items}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} />
                <XAxis
                  dataKey="date"
                  tickFormatter={(value: string) => value.slice(5)}
                  minTickGap={24}
                />
                <YAxis allowDecimals={false} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="count"
                  name="Uploads"
                  stroke="#5267df"
                  strokeWidth={3}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p className="chart-footnote">
            {number(data.uploads.total_uploads)} uploads in this period
          </p>
        </article>

        <article className="panel">
          <div className="panel-heading">
            <div>
              <h2>Document categories</h2>
              <p>Classification distribution</p>
            </div>
          </div>

          {data.categories.categories.length ? (
            <div className="chart">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={data.categories.categories}
                    dataKey="count"
                    nameKey="name"
                    innerRadius={58}
                    outerRadius={90}
                    paddingAngle={3}
                  >
                    {data.categories.categories.map((item, index) => (
                      <Cell
                        key={item.name}
                        fill={[
                          "#5267df",
                          "#16a085",
                          "#e5a13b",
                          "#8b5cf6",
                          "#df6382",
                          "#64748b",
                        ][index % 6]}
                      />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty">No classified documents yet.</div>
          )}
        </article>

        <article className="panel">
          <div className="panel-heading">
            <div>
              <h2>Processing status</h2>
              <p>Processing jobs by status</p>
            </div>
          </div>

          {data.processing.jobs_by_status.length ? (
            <div className="chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={data.processing.jobs_by_status}
                  layout="vertical"
                  margin={{ left: 12, right: 18 }}
                >
                  <CartesianGrid strokeDasharray="3 3" horizontal={false} />
                  <XAxis type="number" allowDecimals={false} />
                  <YAxis dataKey="name" type="category" width={80} />
                  <Tooltip />
                  <Bar
                    dataKey="count"
                    name="Jobs"
                    fill="#5267df"
                    radius={[0, 5, 5, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty">No processing jobs recorded yet.</div>
          )}
        </article>

        <article className="panel">
          <div className="panel-heading">
            <div>
              <h2>File formats</h2>
              <p>Uploaded document MIME types</p>
            </div>
          </div>

          {data.fileTypes.file_types.length ? (
            <div className="chart">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.fileTypes.file_types}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" hide />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar
                    dataKey="count"
                    name="Documents"
                    fill="#16a085"
                    radius={[5, 5, 0, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="empty">No uploaded documents yet.</div>
          )}

          <div className="file-type-list">
            {data.fileTypes.file_types.map((item) => (
              <div className="file-type-row" key={item.name}>
                <span>{item.name}</span>
                <strong>{number(item.count)}</strong>
              </div>
            ))}
          </div>
        </article>

        <article className="panel">
          <div className="panel-heading">
            <div>
              <h2>Document status</h2>
              <p>Current document records</p>
            </div>
          </div>

          {data.processing.documents_by_status.length ? (
            <div className="status-list">
              {data.processing.documents_by_status.map((item) => (
                <div className="status-row" key={item.name}>
                  <div>
                    <span className="status-dot" />
                    {item.name}
                  </div>
                  <strong>{number(item.count)}</strong>
                </div>
              ))}
            </div>
          ) : (
            <div className="empty">No document status data available.</div>
          )}
        </article>
      </section>

      <footer>
        <BarChart3 size={15} />
        IntelliVision AI · Document Analytics
      </footer>
    </main>
  );
}

export default App;