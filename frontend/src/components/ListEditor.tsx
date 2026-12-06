import { useState } from "react";

interface Props {
  label: string;
  hint: string;
  items: string[];
  placeholder: string;
  onChange: (items: string[]) => void;
  max?: number;
}

/** A short editable list of text items: type, press Enter or Add, remove with ×. */
export function ListEditor({ label, hint, items, placeholder, onChange, max = 10 }: Props) {
  const [draft, setDraft] = useState("");
  const full = items.length >= max;

  const add = () => {
    const value = draft.trim();
    if (!value || full) return;
    if (!items.some((i) => i.toLowerCase() === value.toLowerCase())) {
      onChange([...items, value]);
    }
    setDraft("");
  };

  return (
    <fieldset className="field">
      <legend>{label}</legend>
      <p className="hint">{hint}</p>
      {items.length > 0 && (
        <ul className="chips">
          {items.map((item) => (
            <li key={item} className="chip">
              {item}
              <button
                type="button"
                aria-label={`Remove ${item}`}
                onClick={() => onChange(items.filter((i) => i !== item))}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      )}
      <div className="row">
        <input
          value={draft}
          placeholder={full ? `Up to ${max} items` : placeholder}
          disabled={full}
          maxLength={200}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter") {
              e.preventDefault();
              add();
            }
          }}
        />
        <button type="button" className="secondary" onClick={add} disabled={!draft.trim() || full}>
          Add
        </button>
      </div>
    </fieldset>
  );
}
