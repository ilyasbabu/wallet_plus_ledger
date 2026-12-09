import { useEffect, useState, type FormEvent } from "react";
import { api } from "../api";
import type { Transaction, TransactionFilters, TransactionType } from "../types";

const formatMoney = (value: number) =>
  value.toLocaleString("en-US", { style: "currency", currency: "USD" });

export function TransactionsPage() {
  const [balance, setBalance] = useState<number>(0);
  const [txType, setTxType] = useState<TransactionType>("deposit");
  const [amount, setAmount] = useState("");
  const [symbol, setSymbol] = useState("");
  const [quantity, setQuantity] = useState("");
  const [price, setPrice] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [formSuccess, setFormSuccess] = useState<string | null>(null);

  const [items, setItems] = useState<Transaction[]>([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(0);
  const [filters, setFilters] = useState<TransactionFilters>({
    page: 1,
    limit: 10,
    type: "",
    symbol: "",
    start_date: "",
    end_date: "",
  });
  const [loading, setLoading] = useState(true);
  const [listError, setListError] = useState<string | null>(null);

  const loadData = async (activeFilters = filters) => {
    setLoading(true);
    setListError(null);
    try {
      const [balRes, listRes] = await Promise.all([
        api.getBalance(),
        api.getTransactions(activeFilters),
      ]);
      setBalance(balRes.balance);
      setItems(listRes.items);
      setTotal(listRes.total);
      setPages(listRes.pages);
    } catch (err) {
      setListError(err instanceof Error ? err.message : "Failed to load transactions");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData(filters);
  }, [filters]);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setFormError(null);
    setFormSuccess(null);
    setSubmitting(true);

    try {
      if (txType === "deposit" || txType === "withdraw") {
        await api.createTransaction({ type: txType, amount: Number(amount) });
      } else {
        await api.createTransaction({
          type: txType,
          symbol: symbol.trim().toUpperCase(),
          quantity: Number(quantity),
          price: Number(price),
        });
      }
      setAmount("");
      setSymbol("");
      setQuantity("");
      setPrice("");
      setFormSuccess(`${txType.toUpperCase()} recorded.`);
      await loadData({ ...filters, page: 1 });
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Transaction failed");
    } finally {
      setSubmitting(false);
    }
  };

  const isCashTx = txType === "deposit" || txType === "withdraw";

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold text-slate-900">Transactions</h1>
        <div className="text-sm text-slate-600">
          Wallet Balance: <span className="font-semibold text-slate-900">{formatMoney(balance)}</span>
        </div>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl p-5">
        <h2 className="text-base font-semibold text-slate-900 mb-4">New Transaction</h2>

        {formError && (
          <div className="mb-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700">
            {formError}
          </div>
        )}
        {formSuccess && (
          <div className="mb-4 p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-sm text-emerald-700">
            {formSuccess}
          </div>
        )}

        <form onSubmit={handleSubmit} className="grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
          <div>
            <label className="block text-xs font-medium text-slate-600 mb-1">Type</label>
            <select
              value={txType}
              onChange={(e) => {
                setTxType(e.target.value as TransactionType);
                setFormError(null);
                setFormSuccess(null);
              }}
              className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm bg-white"
            >
              <option value="deposit">Deposit</option>
              <option value="withdraw">Withdraw</option>
              <option value="buy">Buy</option>
              <option value="sell">Sell</option>
            </select>
          </div>

          {isCashTx ? (
            <div>
              <label className="block text-xs font-medium text-slate-600 mb-1">Amount ($)</label>
              <input
                type="number"
                step="any"
                min="0.01"
                required
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                placeholder="1000.00"
                className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
              />
            </div>
          ) : (
            <>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Symbol</label>
                <input
                  type="text"
                  required
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value)}
                  placeholder="AAPL"
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm uppercase"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Quantity</label>
                <input
                  type="number"
                  step="any"
                  min="0.000001"
                  required
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  placeholder="10"
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-slate-600 mb-1">Price ($)</label>
                <input
                  type="number"
                  step="any"
                  min="0.0001"
                  required
                  value={price}
                  onChange={(e) => setPrice(e.target.value)}
                  placeholder="185.50"
                  className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
              </div>
            </>
          )}

          <div>
            <button
              type="submit"
              disabled={submitting}
              className="w-full py-2 px-4 bg-slate-900 text-white text-sm font-medium rounded-lg hover:bg-slate-800 disabled:opacity-50 cursor-pointer"
            >
              {submitting ? "Submitting..." : "Submit"}
            </button>
          </div>
        </form>
      </div>

      <div className="bg-white border border-slate-200 rounded-xl overflow-hidden">
        <div className="p-4 border-b border-slate-200 flex flex-wrap gap-3 items-end justify-between">
          <div className="flex flex-wrap gap-3 items-end">
            <div>
              <label className="block text-xs text-slate-500 mb-1">Type</label>
              <select
                value={filters.type ?? ""}
                onChange={(e) => setFilters((f) => ({ ...f, page: 1, type: e.target.value as TransactionType | "" }))}
                className="px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm bg-white"
              >
                <option value="">All</option>
                <option value="deposit">Deposit</option>
                <option value="withdraw">Withdraw</option>
                <option value="buy">Buy</option>
                <option value="sell">Sell</option>
              </select>
            </div>
            <div>
              <label className="block text-xs text-slate-500 mb-1">Symbol</label>
              <input
                type="text"
                value={filters.symbol ?? ""}
                onChange={(e) => setFilters((f) => ({ ...f, page: 1, symbol: e.target.value }))}
                placeholder="e.g. AAPL"
                className="w-28 px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm uppercase"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-500 mb-1">From</label>
              <input
                type="date"
                value={filters.start_date ?? ""}
                onChange={(e) => setFilters((f) => ({ ...f, page: 1, start_date: e.target.value }))}
                className="px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
              />
            </div>
            <div>
              <label className="block text-xs text-slate-500 mb-1">To</label>
              <input
                type="date"
                value={filters.end_date ?? ""}
                onChange={(e) => setFilters((f) => ({ ...f, page: 1, end_date: e.target.value }))}
                className="px-2.5 py-1.5 border border-slate-300 rounded-lg text-sm"
              />
            </div>
            <button
              type="button"
              onClick={() => setFilters({ page: 1, limit: 10, type: "", symbol: "", start_date: "", end_date: "" })}
              className="px-3 py-1.5 text-sm text-slate-600 border border-slate-300 rounded-lg hover:bg-slate-50 cursor-pointer"
            >
              Reset
            </button>
          </div>
          <span className="text-xs text-slate-500">{total} total</span>
        </div>

        {listError && (
          <div className="m-4 p-3 rounded-lg bg-red-50 border border-red-200 text-sm text-red-700">
            {listError}
          </div>
        )}

        {loading ? (
          <div className="p-8 text-center text-sm text-slate-500">Loading transactions...</div>
        ) : items.length === 0 ? (
          <div className="p-8 text-center text-sm text-slate-500">No transactions found.</div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-slate-50 text-slate-600 text-xs uppercase">
                <tr>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Type</th>
                  <th className="px-4 py-3">Symbol</th>
                  <th className="px-4 py-3">Qty</th>
                  <th className="px-4 py-3">Price</th>
                  <th className="px-4 py-3">Total</th>
                  <th className="px-4 py-3">Balance After</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {items.map((tx) => (
                  <tr key={tx.id} className="hover:bg-slate-50">
                    <td className="px-4 py-3 text-slate-600 whitespace-nowrap">
                      {new Date(tx.created_at).toLocaleString()}
                    </td>
                    <td className="px-4 py-3 capitalize font-medium">{tx.type}</td>
                    <td className="px-4 py-3">{tx.symbol ?? "—"}</td>
                    <td className="px-4 py-3">{tx.quantity ?? "—"}</td>
                    <td className="px-4 py-3">{tx.price != null ? formatMoney(tx.price) : "—"}</td>
                    <td className="px-4 py-3 font-medium">{formatMoney(tx.total)}</td>
                    <td className="px-4 py-3 text-slate-600">{formatMoney(tx.balance_after)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {pages > 1 && (
          <div className="px-4 py-3 border-t border-slate-200 flex items-center justify-between text-sm">
            <span className="text-slate-600">
              Page {filters.page} of {pages}
            </span>
            <div className="flex gap-2">
              <button
                disabled={(filters.page ?? 1) <= 1}
                onClick={() => setFilters((f) => ({ ...f, page: (f.page ?? 1) - 1 }))}
                className="px-3 py-1 border border-slate-300 rounded disabled:opacity-40 cursor-pointer"
              >
                Prev
              </button>
              <button
                disabled={(filters.page ?? 1) >= pages}
                onClick={() => setFilters((f) => ({ ...f, page: (f.page ?? 1) + 1 }))}
                className="px-3 py-1 border border-slate-300 rounded disabled:opacity-40 cursor-pointer"
              >
                Next
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
