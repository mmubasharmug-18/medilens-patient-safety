import { Pencil, Plus, RefreshCw, Trash2 } from "lucide-react";
import { useEffect, useState } from "react";
import { Message, Switch, TextField } from "../../components/ui.jsx";
import { adminDeleteDoc, adminKnowledge, adminRebuild, adminSaveDoc } from "../../lib/api.js";
import { DataTable, Loading, Panel } from "./shared.jsx";

const EMPTY = { id: null, title: "", topic: "general", source: "", licence: "", body: "", body_ur: "", body_ro: "", enabled: true };

export default function Knowledge() {
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [form, setForm] = useState(null);
  const [message, setMessage] = useState({ tone: "ok", text: "" });

  const load = () => {
    adminKnowledge().then(setData).catch(setError);
  };
  useEffect(load, []);

  if (!data) return <Loading error={error} reload={load} />;

  const wrap = async (action, done) => {
    try {
      const result = await action();
      if (result?.documents) setData((previous) => ({ ...previous, documents: result.documents }));
      setMessage({ tone: "ok", text: typeof done === "function" ? done(result) : done });
      return true;
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
      return false;
    }
  };

  const save = async (event) => {
    event.preventDefault();
    const { id, ...body } = form;
    if (await wrap(() => adminSaveDoc(id, body), "Document saved.")) setForm(null);
  };

  const columns = [
    {
      key: "title",
      label: "Document",
      render: (row) => (
        <span>
          <span className="font-bold">{row.title}</span>
          <span className="block text-xs text-muted">{row.source}</span>
        </span>
      ),
    },
    { key: "topic", label: "Topic", render: (row) => <span className="chip">{row.topic}</span> },
    { key: "licence", label: "Licence", render: (row) => <span className="text-xs text-muted">{row.licence}</span> },
    {
      key: "enabled",
      label: "Used by assistant",
      render: (row) => (
        <Switch
          checked={row.enabled}
          label={`Use ${row.title}`}
          onChange={(value) =>
            wrap(
              () =>
                adminSaveDoc(row.id, {
                  title: row.title,
                  topic: row.topic,
                  source: row.source,
                  licence: row.licence,
                  body: row.body,
                  body_ur: row.body_ur,
                  body_ro: row.body_ro,
                  enabled: value,
                }),
              value ? "Document turned on." : "Document turned off.",
            )
          }
        />
      ),
    },
    {
      key: "actions",
      label: "",
      render: (row) => (
        <span className="flex gap-1.5">
          <button type="button" onClick={() => setForm({ ...row })} className="chip cursor-pointer">
            <Pencil size={13} />
            Edit
          </button>
          <button
            type="button"
            onClick={() => {
              if (window.confirm(`Delete "${row.title}"?`)) wrap(() => adminDeleteDoc(row.id), "Document deleted.");
            }}
            className="chip cursor-pointer !text-danger"
          >
            <Trash2 size={13} />
            Delete
          </button>
        </span>
      ),
    },
  ];

  const set = (key) => (value) => setForm({ ...form, [key]: value });

  return (
    <Panel
      title="Knowledge base"
      note="The Health Assistant answers only from these documents. Add only text you are allowed to use, and write its source and licence."
      action={
        <span className="flex gap-2">
          <button type="button" onClick={() => setForm(form ? null : { ...EMPTY })} className="btn-accent cursor-pointer">
            <Plus size={16} />
            Add document
          </button>
          <button type="button" onClick={() => wrap(() => adminRebuild(), (result) => `Search index rebuilt: ${result.passages} passages.`)} className="chip cursor-pointer">
            <RefreshCw size={13} />
            Rebuild index
          </button>
        </span>
      }
    >
      {form && (
        <form onSubmit={save} className="well mb-4 grid gap-3 p-4 md:grid-cols-2">
          <TextField id="kt" label="Title" value={form.title} onChange={set("title")} maxLength={120} />
          <div>
            <label htmlFor="ktp" className="text-[13px] font-semibold text-muted">
              Topic
            </label>
            <select id="ktp" value={form.topic} onChange={(event) => set("topic")(event.target.value)} className="well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none">
              {data.topics.map((topic) => (
                <option key={topic} value={topic}>
                  {topic}
                </option>
              ))}
            </select>
          </div>
          <TextField id="ks" label="Source (page or link)" value={form.source} onChange={set("source")} maxLength={200} />
          <TextField id="kl" label="Licence" value={form.licence} onChange={set("licence")} maxLength={200} />
          <div className="md:col-span-2">
            <label htmlFor="kb" className="text-[13px] font-semibold text-muted">
              Text
            </label>
            <textarea id="kb" value={form.body} onChange={(event) => set("body")(event.target.value)} rows={7} maxLength={20000} className="well mt-1.5 w-full resize-y bg-transparent px-4 py-3 text-sm font-medium text-ink outline-none" />
          </div>
          <div className="md:col-span-2">
            <label htmlFor="kbu" className="text-[13px] font-semibold text-muted">
              Urdu text (optional, used when the user picks Urdu)
            </label>
            <textarea id="kbu" dir="rtl" value={form.body_ur} onChange={(event) => set("body_ur")(event.target.value)} rows={4} maxLength={20000} className="well mt-1.5 w-full resize-y bg-transparent px-4 py-3 text-sm font-medium text-ink outline-none" />
          </div>
          <div className="md:col-span-2">
            <label htmlFor="kbr" className="text-[13px] font-semibold text-muted">
              Roman Urdu text (optional)
            </label>
            <textarea id="kbr" value={form.body_ro} onChange={(event) => set("body_ro")(event.target.value)} rows={4} maxLength={20000} className="well mt-1.5 w-full resize-y bg-transparent px-4 py-3 text-sm font-medium text-ink outline-none" />
          </div>
          <div className="flex gap-2 md:col-span-2">
            <button type="submit" className="btn-accent cursor-pointer">
              Save document
            </button>
            <button type="button" onClick={() => setForm(null)} className="chip cursor-pointer">
              Cancel
            </button>
          </div>
        </form>
      )}
      <div className="mb-3">
        <Message tone={message.tone}>{message.text}</Message>
      </div>
      <DataTable columns={columns} rows={data.documents} empty="No documents yet." rowKey={(row) => row.id} />
    </Panel>
  );
}
