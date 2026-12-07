import type {
  ChatMessage,
  Dashboard,
  Game,
  GameInput,
  Meta,
  NbaTeam,
  Player,
  PlayerInput,
  RosterSuggestion,
  Simulation,
  TeamProfile,
  TeamProfileInput,
} from "./types";

const OFFLINE = "Can't reach the server. Is the backend running on port 8000?";

async function parse<T>(res: Response): Promise<T> {
  if (res.ok) return (await res.json()) as T;
  let detail = "";
  try {
    const body = await res.json();
    detail = typeof body.detail === "string" ? body.detail : "";
  } catch {
    /* not JSON */
  }
  throw new Error(detail || `Request failed (${res.status}). Please try again.`);
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const isForm = init?.body instanceof FormData;
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      headers: isForm ? init?.headers : { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new Error(OFFLINE);
  }
  return parse<T>(res);
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  body: JSON.stringify(body),
});

/** Upload with progress (fetch can't report upload progress). */
function uploadWithProgress<T>(
  path: string,
  form: FormData,
  onProgress: (fraction: number) => void,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", path);
    xhr.upload.onprogress = (e) => e.lengthComputable && onProgress(e.loaded / e.total);
    xhr.onerror = () => reject(new Error(OFFLINE));
    xhr.onload = () => {
      const res = new Response(xhr.responseText, { status: xhr.status });
      parse<T>(res).then(resolve, reject);
    };
    xhr.send(form);
  });
}

export const api = {
  meta: () => request<Meta>("/api/meta"),

  getProfile: () => request<TeamProfile>("/api/profile"),
  saveProfile: (input: TeamProfileInput) =>
    request<TeamProfile>("/api/profile", json("PUT", input)),

  nbaTeams: (q: string) => request<NbaTeam[]>(`/api/nba/teams?q=${encodeURIComponent(q)}`),

  listGames: () => request<Game[]>("/api/games"),
  createGame: (input: GameInput) => request<Game>("/api/games", json("POST", input)),
  updateGame: (id: number, input: GameInput) =>
    request<Game>(`/api/games/${id}`, json("PUT", input)),
  dashboard: (id: number) => request<Dashboard>(`/api/games/${id}/dashboard`),
  simulation: (id: number) => request<Simulation>(`/api/games/${id}/simulation`),

  getRoster: (id: number) => request<Player[]>(`/api/games/${id}/roster`),
  saveRoster: (id: number, players: PlayerInput[]) =>
    request<Player[]>(`/api/games/${id}/roster`, json("PUT", players)),
  nbaRoster: (id: number) => request<RosterSuggestion>(`/api/games/${id}/roster/nba`),
  parseRoster: (id: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<RosterSuggestion>(`/api/games/${id}/roster/parse`, {
      method: "POST",
      body: form,
    });
  },

  uploadClips: (id: number, files: File[], onProgress: (f: number) => void) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    return uploadWithProgress<{ queued: number[] }>(`/api/games/${id}/clips`, form, onProgress);
  },
  rebuildReport: (id: number) => request<{ status: string }>(`/api/games/${id}/report`, {
    method: "POST",
  }),
  refreshNbaStats: (id: number) =>
    request<{ status: string }>(`/api/games/${id}/nba-stats`, { method: "POST" }),
  saveCardOrder: (id: number, keys: string[]) =>
    request<{ keys: string[] }>(`/api/games/${id}/card-order`, json("PUT", { keys })),

  chatHistory: (id: number) => request<ChatMessage[]>(`/api/games/${id}/chat`),
  sendChat: (id: number, message: string) =>
    request<ChatMessage[]>(`/api/games/${id}/chat`, json("POST", { message })),
  resolveProposal: (id: number, messageId: number, apply: boolean) =>
    request<ChatMessage>(`/api/games/${id}/chat/${messageId}/${apply ? "apply" : "dismiss"}`, {
      method: "POST",
    }),
};
