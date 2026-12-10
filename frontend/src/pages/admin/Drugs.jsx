import { BadgeCheck, Pencil, Plus } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { Message, TextField } from "../../components/ui.jsx";
import { adminAddBrand, adminAddInteraction, adminDrugs, adminEditInteraction, adminVerify } from "../../lib/api.js";
import { DataTable, Panel, fieldSmall } from "./shared.jsx";

const SEVERITY_TONE = { major: "tone-danger", moderate: "tone-warn", minor: "tone-ok" };
const selectClass = "well mt-1.5 w-full bg-transparent px-4 py-2.5 text-sm font-medium text-ink outline-none";

function SaltSelect({ id, label, salts, value, onChange }) {
  return (
    <div>
      <label htmlFor={id} className="text-[13px] font-semibold text-muted">
        {label}
      </label>
      <select id={id} value={value} onChange={(event) => onChange(event.target.value)} className={selectClass}>
        <option value="">Choose</option>
        {salts.map((salt) => (
          <option key={salt.id} value={salt.id}>
            {salt.name}
          </option>
        ))}
      </select>
    </div>
  );
}

export default function Drugs() {
  const [data, setData] = useState(null);
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("");
  const [message, setMessage] = useState({ tone: "ok", text: "" });
  const [editing, setEditing] = useState(null);
  const [verifying, setVerifying] = useState(null);
  const [adding, setAdding] = useState(null);
  const [brand, setBrand] = useState(null);

  const load = useCallback(() => {
    const params = {};
    if (query) params.q = query;
    if (filter) params.verified = filter === "yes";
    adminDrugs(params)
      .then(setData)
      .catch((failure) => setMessage({ tone: "danger", text: failure.message }));
  }, [query, filter]);

  useEffect(() => {
    const timer = setTimeout(load, 250);
    return () => clearTimeout(timer);
  }, [load]);

  const run = async (action, done, after) => {
    try {
      await action();
      setMessage({ tone: "ok", text: done });
      after?.();
      load();
    } catch (failure) {
      setMessage({ tone: "danger", text: failure.message });
    }
  };

  const columns = [
    {
      key: "pair",
      label: "Pair",
      render: (row) => (
        <span className="font-bold">
          {row.salt_a} + {row.salt_b}
        </span>
      ),
    },
    { key: "severity", label: "Severity", render: (row) => <span className={`chip ${SEVERITY_TONE[row.severity]}`}>{row.severity}</span> },
    {
      key: "effect",
      label: "Effect and advice",
      render: (row) => (
        <span className="text-xs text-muted">
          {row.effect} {row.advice}
        </span>
      ),
    },
    {
      key: "verified",
      label: "Verified",
      render: (row) =>
        row.verified ? (
          <span className="chip tone-ok" title={row.verified_source}>
            <BadgeCheck size={13} />
            {row.verified_source || "Yes"}
          </span>
        ) : (
          <span className="chip">Not yet</span>
        ),
    },
    {
      key: "actions",
      label: "",
      render: (row) => (
        <span className="flex gap-1.5">
          <button type="button" onClick={() => setVerifying({ id: row.id, source: row.verified_source || "", on: !row.verified })} className="chip cursor-pointer">
            {row.verified ? "Unverify" : "Verify"}
          </button>
          <button
            type="button"
            onClick={() => setEditing({ id: row.id, severity: row.severity, effect: row.effect, advice: row.advice, organs: row.organs || "" })}
            className="chip cursor-pointer"
          >
            <Pencil size={13} />
            Edit
          </button>
        </span>
      ),
    },
  ];

  const salts = data?.salts || [];

  return (
    <div className="space-y-4">
      <Panel
        title="Drug data"
        note={data ? `${data.summary.verified} of ${data.summary.total} interaction pairs checked against a public source. Editing a pair clears its verified mark.` : ""}
        action={
          <span className="flex gap-2">
            <button type="button" onClick={() => setAdding(adding ? null : { salt_a_id: "", salt_b_id: "", severity: "moderate", effect: "", advice: "", organs: "" })} className="btn-accent cursor-pointer">
              <Plus size={16} />
              Interaction
            </button>
            <button type="button" onClick={() => setBrand(brand ? null : { name: "", salt_id: "", strength: "", form: "tablet" })} className="chip cursor-pointer">
              <Plus size={13} />
              Brand
            </button>
          </span>
        }
      >
        {adding && (
          <form
            className="well mb-4 grid gap-3 p-4 md:grid-cols-2"
            onSubmit={(event) => {
              event.preventDefault();
              run(
                () => adminAddInteraction({ ...adding, salt_a_id: Number(adding.salt_a_id), salt_b_id: Number(adding.salt_b_id) }),
                "Interaction added.",
                () => setAdding(null),
              );
            }}
          >
            <SaltSelect id="ia" label="First salt" salts={salts} value={adding.salt_a_id} onChange={(value) => setAdding({ ...adding, salt_a_id: value })} />
            <SaltSelect id="ib" label="Second salt" salts={salts} value={adding.salt_b_id} onChange={(value) => setAdding({ ...adding, salt_b_id: value })} />
            <div>
              <label htmlFor="isev" className="text-[13px] font-semibold text-muted">
                Severity
              </label>
              <select id="isev" value={adding.severity} onChange={(event) => setAdding({ ...adding, severity: event.target.value })} className={selectClass}>
                <option value="minor">Minor</option>
                <option value="moderate">Moderate</option>
                <option value="major">Major</option>
              </select>
            </div>
            <TextField id="iorg" label="Organs (optional)" value={adding.organs} onChange={(value) => setAdding({ ...adding, organs: value })} maxLength={60} />
            <TextField id="ieff" label="What happens" value={adding.effect} onChange={(value) => setAdding({ ...adding, effect: value })} maxLength={400} />
            <TextField id="iadv" label="What to do" value={adding.advice} onChange={(value) => setAdding({ ...adding, advice: value })} maxLength={400} />
            <div className="md:col-span-2">
              <button type="submit" className="btn-accent cursor-pointer">
                Save interaction
              </button>
            </div>
          </form>
        )}
        {brand && (
          <form
            className="well mb-4 grid gap-3 p-4 md:grid-cols-2"
            onSubmit={(event) => {
              event.preventDefault();
              run(() => adminAddBrand({ ...brand, salt_id: Number(brand.salt_id) }), "Brand added.", () => setBrand(null));
            }}
          >
            <TextField id="bn" label="Brand name" value={brand.name} onChange={(value) => setBrand({ ...brand, name: value })} maxLength={60} />
            <SaltSelect id="bs" label="Salt" salts={salts} value={brand.salt_id} onChange={(value) => setBrand({ ...brand, salt_id: value })} />
            <TextField id="bst" label="Strength, e.g. 500 mg" value={brand.strength} onChange={(value) => setBrand({ ...brand, strength: value })} maxLength={30} />
            <TextField id="bf" label="Form, e.g. tablet" value={brand.form} onChange={(value) => setBrand({ ...brand, form: value })} maxLength={30} />
            <div className="md:col-span-2">
              <button type="submit" className="btn-accent cursor-pointer">
                Save brand
              </button>
            </div>
          </form>
        )}
        {verifying && (
          <form
            className="well mb-4 flex flex-wrap items-end gap-3 p-4"
            onSubmit={(event) => {
              event.preventDefault();
              run(() => adminVerify(verifying.id, { verified: verifying.on, source: verifying.source }), verifying.on ? "Marked as verified." : "Verified mark removed.", () => setVerifying(null));
            }}
          >
            {verifying.on && (
              <div className="min-w-[16rem] flex-1">
                <TextField id="vs" label="Public source you checked (page name or link)" value={verifying.source} onChange={(value) => setVerifying({ ...verifying, source: value })} maxLength={200} />
              </div>
            )}
            <button type="submit" className="btn-accent cursor-pointer">
              {verifying.on ? "Save as verified" : "Remove verified mark"}
            </button>
            <button type="button" onClick={() => setVerifying(null)} className="chip cursor-pointer">
              Cancel
            </button>
          </form>
        )}
        {editing && (
          <form
            className="well mb-4 grid gap-3 p-4 md:grid-cols-2"
            onSubmit={(event) => {
              event.preventDefault();
              const { id, ...body } = editing;
              run(() => adminEditInteraction(id, body), "Interaction updated.", () => setEditing(null));
            }}
          >
            <div>
              <label htmlFor="esev" className="text-[13px] font-semibold text-muted">
                Severity
              </label>
              <select id="esev" value={editing.severity} onChange={(event) => setEditing({ ...editing, severity: event.target.value })} className={selectClass}>
                <option value="minor">Minor</option>
                <option value="moderate">Moderate</option>
                <option value="major">Major</option>
              </select>
            </div>
            <TextField id="eorg" label="Organs" value={editing.organs} onChange={(value) => setEditing({ ...editing, organs: value })} maxLength={60} />
            <TextField id="eeff" label="What happens" value={editing.effect} onChange={(value) => setEditing({ ...editing, effect: value })} maxLength={400} />
            <TextField id="eadv" label="What to do" value={editing.advice} onChange={(value) => setEditing({ ...editing, advice: value })} maxLength={400} />
            <div className="flex gap-2 md:col-span-2">
              <button type="submit" className="btn-accent cursor-pointer">
                Save changes
              </button>
              <button type="button" onClick={() => setEditing(null)} className="chip cursor-pointer">
                Cancel
              </button>
            </div>
          </form>
        )}
        <div className="mb-4 flex flex-wrap gap-3">
          <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search a salt" aria-label="Search salts" className={`${fieldSmall} max-w-xs`} />
          <select value={filter} onChange={(event) => setFilter(event.target.value)} aria-label="Filter by verified" className={`${fieldSmall} max-w-[11rem]`}>
            <option value="">All pairs</option>
            <option value="yes">Verified</option>
            <option value="no">Not verified</option>
          </select>
        </div>
        <div className="mb-3">
          <Message tone={message.tone}>{message.text}</Message>
        </div>
        {data ? <DataTable columns={columns} rows={data.interactions} empty="No pairs match." rowKey={(row) => row.id} /> : <div className="skeleton h-40" />}
      </Panel>
    </div>
  );
}
