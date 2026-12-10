export function DataTable({ columns, rows, empty = "Nothing to show.", rowKey = (row, index) => index }) {
  if (!rows || rows.length === 0) return <p className="well p-5 text-sm text-muted">{empty}</p>;
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-[40rem] border-separate border-spacing-y-1.5 text-left text-sm">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column.key} scope="col" className="px-3 pb-1 text-xs font-bold uppercase tracking-wide text-muted">
                {column.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, index) => (
            <tr key={rowKey(row, index)} className="well align-middle">
              {columns.map((column, position) => (
                <td
                  key={column.key}
                  className={`px-3 py-2.5 ${position === 0 ? "rounded-l-[1.1rem]" : ""} ${position === columns.length - 1 ? "rounded-r-[1.1rem]" : ""}`}
                >
                  {column.render ? column.render(row) : row[column.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function Panel({ title, note, action, children }) {
  return (
    <div className="glass-card p-5 sm:p-6">
      <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-extrabold">{title}</h2>
          {note && <p className="mt-1 text-sm text-muted">{note}</p>}
        </div>
        {action}
      </div>
      {children}
    </div>
  );
}

export function Loading({ error, reload }) {
  if (error) {
    return (
      <div className="well p-5 text-sm text-muted">
        This section could not be loaded: {error.message}
        <button type="button" onClick={reload} className="chip ml-3 cursor-pointer">
          Try again
        </button>
      </div>
    );
  }
  return <div className="skeleton h-48" aria-busy="true" />;
}

export const fieldSmall = "well w-full bg-transparent px-3 py-2 text-sm font-medium text-ink outline-none";
