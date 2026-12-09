export interface User {
  id: string;
  name: string;
  email: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface WalletBalance {
  user_id: string;
  balance: number;
  updated_at: string;
}

export interface SymbolPnL {
  symbol: string;
  quantity_held: number;
  avg_cost: number;
  current_price: number | null;
  realized_pnl: number;
  unrealized_pnl: number;
}

export interface PnLResponse {
  realized_pnl: number;
  unrealized_pnl: number;
  total_pnl: number;
  symbols: SymbolPnL[];
}

export type TransactionType = "deposit" | "withdraw" | "buy" | "sell";

export interface Transaction {
  id: string;
  type: TransactionType;
  symbol: string | null;
  amount: number | null;
  quantity: number | null;
  price: number | null;
  total: number;
  balance_after: number;
  created_at: string;
}

export interface TransactionListResponse {
  items: Transaction[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface TransactionFilters {
  page?: number;
  limit?: number;
  type?: TransactionType | "";
  symbol?: string;
  start_date?: string;
  end_date?: string;
}

export type TransactionPayload =
  | { type: "deposit" | "withdraw"; amount: number }
  | { type: "buy" | "sell"; symbol: string; quantity: number; price: number };
