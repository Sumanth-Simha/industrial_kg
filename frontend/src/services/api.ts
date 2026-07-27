import axios from "axios";

export interface QueryRequest {
  question: string;
}

export interface QueryResponse {
  question: string;
  answer: string;
  cypher: string;
  records: unknown[];
  execution_time: number;
}

function resolveBaseUrl() {
  const raw =
    typeof import.meta !== "undefined"
      ? (import.meta as { env?: { VITE_API_URL?: string } }).env?.VITE_API_URL
      : undefined;

  if (!raw) {
    return "/api";
  }

  const trimmed = raw.replace(/\/+$/, "");
  return trimmed.endsWith("/api") ? trimmed : `${trimmed}/api`;
}

const BASE_URL = resolveBaseUrl();

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  // A request can make separate model calls to generate Cypher and an answer.
  // This intentionally exceeds their bounded backend timeouts.
  timeout: 90_000,
});

export async function askQuestion(question: string): Promise<QueryResponse> {
  const { data } = await api.post<QueryResponse>("/query", { question });
  return data;
}
