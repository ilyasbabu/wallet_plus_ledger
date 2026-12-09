import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { user, logout } = useAuth();
  const { pathname } = useLocation();

  const linkClass = (path: string) =>
    `px-3 py-1.5 rounded-md text-sm font-medium transition ${
      pathname === path
        ? "bg-slate-900 text-white"
        : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
    }`;

  return (
    <header className="bg-white border-b border-slate-200">
      <div className="max-w-6xl mx-auto px-4 h-14 flex items-center justify-between">
        <div className="flex items-center gap-6">
          <Link to="/" className="font-semibold text-slate-900 tracking-tight">
            Wallet &amp; Ledger
          </Link>
          <nav className="flex items-center gap-2">
            <Link to="/" className={linkClass("/")}>
              Dashboard
            </Link>
            <Link to="/transactions" className={linkClass("/transactions")}>
              Transactions
            </Link>
          </nav>
        </div>

        <div className="flex items-center gap-4">
          <span className="text-sm text-slate-600 hidden sm:inline">{user?.name}</span>
          <button
            onClick={logout}
            className="text-sm font-medium text-slate-600 hover:text-red-600 cursor-pointer"
          >
            Logout
          </button>
        </div>
      </div>
    </header>
  );
}
