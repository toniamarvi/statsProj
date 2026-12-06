import type { TeamProfile, TeamProfileInput } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new Error("Can't reach the server. Is the backend running on port 8000?");
  }
  if (!res.ok) {
    throw new Error(`Request failed (${res.status}). Please try again.`);
  }
  return (await res.json()) as T;
}

export const api = {
  getProfile: () => request<TeamProfile>("/api/profile"),
  saveProfile: (input: TeamProfileInput) =>
    request<TeamProfile>("/api/profile", { method: "PUT", body: JSON.stringify(input) }),
};
