import type {
  PnLResponse,
  TokenResponse,
  Transaction,
  TransactionFilters,
  TransactionListResponse,
  TransactionPayload,
  User,
  WalletBalance,
} from "./types";

const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = localStorage.getItem("token");
  const headers = new Headers(options.headers);
  headers.set("Content-Type", "application/json");
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401 && token) {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    window.dispatchEvent(new Event("auth:expired"));
  }

  if (!res.ok) {
    const body = await res.json().catch(() => null);
    const detail = body?.detail;
    const message = Array.isArray(detail)
      ? detail.map((d: { msg?: string }) => d.msg).join(", ")
      : detail || `Request failed (${res.status})`;
    throw new Error(message);
  }

  return res.json() as Promise<T>;
}

export const api = {
  register: (name: string, email: string, password: string) =>
    request<User>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ name, email, password }),
    }),

  login: (email: string, password: string) =>
    request<TokenResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),

  getBalance: () => request<WalletBalance>("/wallet/balance"),

  getPnL: () => request<PnLResponse>("/pnl"),

  setPrice: (symbol: string, price: number) =>
    request(`/prices/${encodeURIComponent(symbol)}`, {
      method: "PUT",
      body: JSON.stringify({ price }),
    }),

  createTransaction: (payload: TransactionPayload) =>
    request<Transaction>("/transactions", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getTransactions: (filters: TransactionFilters = {}) => {
    const params = new URLSearchParams();
    if (filters.page) params.set("page", String(filters.page));
    if (filters.limit) params.set("limit", String(filters.limit));
    if (filters.type) params.set("type", filters.type);
    if (filters.symbol) params.set("symbol", filters.symbol.trim());
    if (filters.start_date) params.set("start_date", filters.start_date);
    if (filters.end_date) params.set("end_date", filters.end_date);
    const qs = params.toString();
    return request<TransactionListResponse>(`/transactions${qs ? `?${qs}` : ""}`);
  },
};
