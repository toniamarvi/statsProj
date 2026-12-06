import { useRef, useState } from "react";
import { api } from "../api";
import { useGames } from "../hooks/games";

interface Props {
  gameId: number;
  optional: boolean; // NBA games: clips are optional but recommended
  compact?: boolean;
  /** Hide the optional/required note when the surrounding panel already says it. */
  bare?: boolean;
  onUploaded: () => void;
}

const ACCEPT = ".mp4,.m4v,.mov,.webm,.mpeg,.mpg,.avi,video/*";
const MAX_FILES = 10;

/** Drag-and-drop / click-to-choose clip upload: the dashboard's entry point. */
export function UploadBox({ gameId, optional, compact, bare, onUploaded }: Props) {
  const { meta } = useGames();
  const input = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [progress, setProgress] = useState<number | null>(null);
  const [error, setError] = useState("");

  const send = async (list: FileList | null) => {
    const files = Array.from(list ?? []);
    if (!files.length) return;
    if (files.length > MAX_FILES) {
      setError(`Upload up to ${MAX_FILES} clips at a time.`);
      return;
    }
    setError("");
    setProgress(0);
    try {
      await api.uploadClips(gameId, files, setProgress);
      onUploaded();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setProgress(null);
    }
  };

  const seconds = Math.round(meta?.max_clip_seconds ?? 60);
  return (
    <div
      className={`upload ${compact ? "compact" : ""} ${dragging ? "dragging" : ""}`}
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        send(e.dataTransfer.files);
      }}
    >
      <input
        ref={input}
        type="file"
        multiple
        hidden
        accept={ACCEPT}
        onChange={(e) => {
          send(e.target.files);
          e.target.value = "";
        }}
      />
      {progress !== null ? (
        <div className="progress" aria-live="polite">
          <span>Uploading… {Math.round(progress * 100)}%</span>
          <div className="bar">
            <div style={{ width: `${progress * 100}%` }} />
          </div>
        </div>
      ) : (
        <>
          <strong>{compact ? "Add more clips" : "Upload clips of the opponent"}</strong>
          <p className="muted">
            Drag clips here or{" "}
            <button type="button" className="link" onClick={() => input.current?.click()}>
              choose files
            </button>
            . Up to {MAX_FILES} at a time, about 60 seconds each (max {seconds}s).
          </p>
          {bare ? null : optional ? (
            <p className="recommend">
              Optional for NBA games. <strong>Highly recommended for the most accurate
              analysis</strong>: film shows the screens, pops and coverages stats can't.
            </p>
          ) : (
            !compact && <p className="muted">At least one clip is needed to build the dashboard.</p>
          )}
          <p className="hint">Videos are deleted as soon as they're analyzed.</p>
        </>
      )}
      {error && <p className="err">{error}</p>}
    </div>
  );
}
