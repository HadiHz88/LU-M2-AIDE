import { useEffect, useState } from "react";
import { api } from "../api.js";

// Shows the live API health so you can prove, from the browser, that the
// frontend -> backend -> database chain works wherever the app is deployed.
export default function About() {
  const [health, setHealth] = useState(null);
  const [info, setInfo] = useState(null);

  useEffect(() => {
    api("/health").then(setHealth).catch(() => setHealth({ status: "unreachable" }));
    api("/info").then(setInfo).catch(() => setInfo(null));
  }, []);

  return (
    <article className="detail">
      <h1>About</h1>
      <p>
        Campus Events is a three-tier web application built for the AIDE501 DevOps course: a React
        frontend served by nginx, a Node.js/Express REST API, and a PostgreSQL database, each in its
        own container and, on Kubernetes, in its own Deployment.
      </p>
      <pre className="diagram">{`Browser ─► Ingress ─► frontend (nginx) ─/api─► backend (Express) ─► db (PostgreSQL)
  :80        host rule   Service :8080            Service :3000            Service :5432 + PVC`}</pre>

      <h2>System status</h2>
      <p>
        API: <strong>{health?.status ?? "checking…"}</strong>
        {health?.db && <> · Database: <strong>{health.db}</strong></>}
      </p>

      {/* Refresh the page: with several backend replicas the pod name changes,
          because the Kubernetes Service load-balances each request. */}
      {info && (
        <table className="info">
          <tbody>
            <tr><th>Backend version</th><td>{info.version}</td></tr>
            <tr><th>Frontend version</th><td>{import.meta.env.VITE_APP_VERSION ?? "dev"}</td></tr>
            <tr><th>Served by pod</th><td><code>{info.pod}</code></td></tr>
            <tr><th>Environment</th><td>{info.environment}</td></tr>
            {info.message && <tr><th>Message</th><td>{info.message}</td></tr>}
          </tbody>
        </table>
      )}

      <h2>REST API</h2>
      <table>
        <thead><tr><th>Method</th><th>Path</th><th>Auth</th></tr></thead>
        <tbody>
          <tr><td>GET</td><td>/api/health · /api/livez · /api/info</td><td>–</td></tr>
          <tr><td>GET</td><td>/api/stats</td><td>–</td></tr>
          <tr><td>POST</td><td>/api/auth/register · /api/auth/login</td><td>–</td></tr>
          <tr><td>GET</td><td>/api/auth/me</td><td>Bearer</td></tr>
          <tr><td>GET</td><td>/api/events?q=&amp;category=</td><td>–</td></tr>
          <tr><td>GET</td><td>/api/events/:id</td><td>–</td></tr>
          <tr><td>POST</td><td>/api/events</td><td>Bearer</td></tr>
          <tr><td>DELETE</td><td>/api/events/:id</td><td>Bearer (organizer)</td></tr>
          <tr><td>GET · POST</td><td>/api/events/:id/rsvp</td><td>Bearer</td></tr>
        </tbody>
      </table>
    </article>
  );
}
