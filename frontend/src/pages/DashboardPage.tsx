import { useEffect, useState } from "react";
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api } from "../api";
import type { PnLResponse } from "../types";

const formatMoney = (value: number) =>
  value.toLocaleString("en-US", { style: "currency", currency: "USD" });

function PnLCard({ label, value }: { label: string; value: number }) {
  const isPositive = value >= 0;
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-4">
      <p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`text-2xl font-semibold mt-1 ${isPositive ? "text-emerald-600" : "text-red-600"}`}>
        {value > 0 ? `+${formatMoney(value)}` : formatMoney(value)}
      </p>
    </div>
  );
}

export function DashboardPage() {
  const [balance, setBalance] = useState<number>(0);
  const [pnl, setPnl] = useState<PnLResponse | null>(null);
  const [priceInputs, setPriceInputs] = useState<Record<string, string>>({});
  const [savingSymbol, setSavingSymbol] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadDashboard = async () => {
    setError(null);
    setLoading(true);
    try {
      const [walletRes, pnlRes] = await Promise.all([api.getBalance(), api.getPnL()]);
      setBalance(walletRes.balance);
      setPnl(pnlRes);
      const initialInputs: Record<string, string> = {};
      for (const s of pnlRes.symbols) {
        initialInputs[s.symbol] = s.current_price != null ? String(s.current_price) : "";
      }
      setPriceInputs(initialInputs);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load dashboard");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const handlePriceUpdate = async (symbol: string) => {
    const num = Number(priceInputs[symbol]);
    if (!num || num <= 0) return;
    setSavingSymbol(symbol);
    setError(null);
    try {
      await api.setPrice(symbol, num);
      const updated = await api.getPnL();
      setPnl(updated);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update price");
    } finally {
      setSavingSymbol(null);
    }
  };

  if (loading) {
    return <div className="p-8 text-center text-sm text-slate-500">Loading dashboard...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-slate-900">Portfolio Overview</h1>
        <button
          onClick={loadDashboard}
          className="px-3 py-1.5 text-sm border border-slate-300 rounded-lg bg-white hover:bg-slate-50 cursor-pointer"
        >
          Refresh
        </button>
      </div>

      {error && (
        <div className="p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-xl p-4">
          <p className="text-xs font-medium uppercase tracking-wide text-slate-500">Wallet Balance</p>
          <p className="text-2xl font-semibold text-slate-900 mt-1">{formatMoney(balance)}</p>
        </div>
        <PnLCard label="Realized P&L" value={pnl?.realized_pnl ?? 0} />
        <PnLCard label="Unrealized P&L" value={pnl?.unrealized_pnl ?? 0} />
        <PnLCard label="Total P&L" value={pnl?.total_pnl ?? 0} />
      </div>

      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-base font-semibold text-slate-900 mb-4">P&amp;L by Symbol</h2>
        {!pnl || pnl.symbols.length === 0 ? (
          <p className="text-sm text-slate-500 py-8 text-center">
            No trading activity yet. Add a deposit and buy an asset on the Transactions page.
          </p>
        ) : (
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={pnl.symbols}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis dataKey="symbol" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip formatter={(val: number) => formatMoney(val)} />
                <Legend />
                <Bar dataKey="realized_pnl" name="Realized P&L" fill="#0f172a" radius={[4, 4, 0, 0]} />
                <Bar dataKey="unrealized_pnl" name="Unrealized P&L" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>

      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">Holdings &amp; Symbol Breakdown</h2>
        </div>
        {!pnl || pnl.symbols.length === 0 ? (
          <p className="text-sm text-slate-500 p-6 text-center">No symbols held or traded yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3">Symbol</th>
                  <th className="px-4 py-3">Qty Held</th>
                  <th className="px-4 py-3">Avg Cost</th>
                  <th className="px-4 py-3">Current Price</th>
                  <th className="px-4 py-3">Realized</th>
                  <th className="px-4 py-3">Unrealized</th>
                  <th className="px-4 py-3">Update Market Price</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {pnl.symbols.map((row) => (
                  <tr key={row.symbol} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-medium text-slate-900">{row.symbol}</td>
                    <td className="px-4 py-3">{row.quantity_held}</td>
                    <td className="px-4 py-3">{formatMoney(row.avg_cost)}</td>
                    <td className="px-4 py-3">
                      {row.current_price != null ? formatMoney(row.current_price) : <span className="text-slate-400">Not set</span>}
                    </td>
                    <td className={`px-4 py-3 font-medium ${row.realized_pnl >= 0 ? "text-emerald-600" : "text-red-600"}`}>
                      {formatMoney(row.realized_pnl)}
                    </td>
                    <td className={`px-4 py-3 font-medium ${row.unrealized_pnl >= 0 ? "text-emerald-600" : "text-red-600"}`}>
                      {formatMoney(row.unrealized_pnl)}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <input
                          type="number"
                          step="any"
                          min="0.0001"
                          value={priceInputs[row.symbol] ?? ""}
                          onChange={(e) =>
                            setPriceInputs((prev) => ({ ...prev, [row.symbol]: e.target.value }))
                          }
                          placeholder="Price"
                          className="w-24 px-2 py-1 border border-slate-300 rounded text-xs"
                        />
                        <button
                          onClick={() => handlePriceUpdate(row.symbol)}
                          disabled={savingSymbol === row.symbol}
                          className="px-2.5 py-1 bg-slate-900 text-white text-xs rounded hover:bg-slate-800 disabled:opacity-50 cursor-pointer"
                        >
                          {savingSymbol === row.symbol ? "..." : "Set"}
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
