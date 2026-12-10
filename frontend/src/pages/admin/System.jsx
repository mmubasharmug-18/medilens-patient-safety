import { DatabaseBackup, HardDrive, Cpu } from "lucide-react";
import { useEffect, useState } from "react";
import { Message, formatBytes, formatStamp } from "../../components/ui.jsx";
import { adminBackup, adminRestore, adminSystem } from "../../lib/api.js";
import { Loading, Panel } from "./shared.jsx";

export default function System() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState({ tone: "ok", text: "" });

  const load = () => {
    adminSystem().then(setData).catch(setError);
  };
  useEffect(load, []);

  if (!data) return <Loading error={error} reload={load} />;

  const backup = async () => {
    try {
      const result = await adminBackup();
      setMessage({ tone: "ok", text: `Backup saved as ${result.name}.` });
      load();
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const restore = async (name) => {
    if (!window.confirm(`Restore ${name}? Everything saved after that backup will be lost.`)) return;
    try {
      await adminRestore(name);
      setMessage({ tone: "ok", text: `Restored ${name}. Sign in again if asked.` });
      load();
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const model = data.model;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-3">
        <div className="glass-card p-5">
          <Cpu size={20} className="mb-2 text-accent" aria-hidden="true" />
          <p className="text-sm font-extrabold">Language model</p>
          <p className="mt-1 text-sm text-muted">
            {model.ollama_model ? `Ollama model ${model.ollama_model} is connected.` : model.model_file ? (model.loaded ? `${model.model_file} is loaded.` : model.error ? `Could not load ${model.model_file}: ${model.error}` : `${model.model_file} found. It loads on the first question.`) : "No model file found. The assistant shows passages only."}
          </p>
          {!model.ollama_model && model.ollama_error && <p className="mt-1 text-xs text-muted">{model.ollama_error}</p>}
          {!model.ollama_model && !model.model_file && model.error && <p className="mt-1 text-xs text-muted">{model.error}</p>}
          <p className="mt-2 text-xs text-muted">Knowledge passages: {data.knowledge_passages}</p>
        </div>
        <div className="glass-card p-5">
          <HardDrive size={20} className="mb-2 text-accent" aria-hidden="true" />
          <p className="text-sm font-extrabold">Storage</p>
          <p className="mt-1 text-sm text-muted">Database: {formatBytes(data.database_bytes)}</p>
          <p className="text-sm text-muted">Backups: {data.last_backup ? formatBytes(data.last_backup.size) + " (last one)" : "none yet"}</p>
          <p className="mt-2 text-xs text-muted">Stored in the MEDILENS data folder on this computer.</p>
        </div>
        <div className="glass-card p-5">
          <DatabaseBackup size={20} className="mb-2 text-accent" aria-hidden="true" />
          <p className="text-sm font-extrabold">Safety</p>
          <p className="mt-1 text-sm text-muted">Password hashing: {data.password_hashing}</p>
          <p className="text-sm text-muted">
            Interactions verified: {data.interactions.verified} of {data.interactions.total}
          </p>
          <p className="text-sm text-muted">Last backup: {data.last_backup ? formatBytes(data.last_backup.size) + ", " + formatStamp(new Date(data.last_backup.modified * 1000).toISOString()) : "never"}</p>
        </div>
      </div>
      <Panel
        title="Backups"
        note="A backup is a copy of the whole database. Restoring replaces current data."
        action={
          <button type="button" onClick={backup} className="btn-accent cursor-pointer">
            Back up now
          </button>
        }
      >
        <div className="mb-3">
          <Message tone={message.tone}>{message.text}</Message>
        </div>
        {data.backups.length === 0 ? (
          <p className="well p-4 text-sm text-muted">No backups yet.</p>
        ) : (
          <ul className="space-y-2">
            {data.backups.map((item) => (
              <li key={item.name} className="well flex flex-wrap items-center justify-between gap-3 px-4 py-2.5 text-sm">
                <span>
                  <span className="font-bold">{item.name}</span>
                  <span className="ml-2 text-xs text-muted">{formatBytes(item.size)}</span>
                </span>
                <button type="button" onClick={() => restore(item.name)} className="chip cursor-pointer">
                  Restore
                </button>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
