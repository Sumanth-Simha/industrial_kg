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

const BASE_URL =
  (typeof import.meta !== "undefined" && (import.meta as { env?: { VITE_API_URL?: string } }).env?.VITE_API_URL) ||
  "http://localhost:8000";

export const api = axios.create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 60_000,
});

export async function askQuestion(question: string): Promise<QueryResponse> {
  const { data } = await api.post<QueryResponse>("/api/query", { question });
  return data;
}
