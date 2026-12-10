# Mini Wallet & Trading Ledger

A full-stack wallet and trading ledger built with **FastAPI**, **MongoDB**, and **React + TypeScript**.

## Tech Stack

- **Backend:** Python 3.12, FastAPI, MongoDB, Motor, bcrypt, PyJWT, pytest
- **Frontend:** React 18, TypeScript, Tailwind CSS, axios, VITE, recharts

## Project Structure

```text
wallet_plus_ledger/
├── backend/
│   ├── app/
│   │   ├── core/          # bcrypt password hashing & JWT Bearer auth
│   │   ├── routers/       # auth, wallet, transactions, prices, pnl
│   │   ├── schemas/       # Pydantic request/response models & /docs examples
│   │   ├── services/      # business logic & atomic wallet updates
│   │   ├── config.py      # settings loaded from .env
│   │   ├── db.py          # Motor connection & indexes
│   │   └── main.py        # FastAPI entrypoint
│   ├── scripts/seed.py    # demo account & sample ledger seeder
│   ├── tests/             # pytest suite (mongomock-motor + httpx)
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api.ts
│       ├── context/AuthContext.tsx
│       ├── components/Navbar.tsx
│       └── pages/         # AuthPage, DashboardPage, TransactionsPage
├── .env.example
└── docker-compose.yml
```

---

## Setup & Running Locally

### 1. Environment Configuration
Copy `.env.example` to `.env` in the repository root and configure variables:

```bash
cp .env.example .env
```

### 2. Backend (FastAPI)

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- API at `http://127.0.0.1:8000`
- Swagger docs at `http://127.0.0.1:8000/docs`
  

### 3. Seed Sample Data
From `backend/`:

```bash
python -m scripts.seed
```

This creates an account and executes some transactions.

### 4. Run Backend Tests

```bash
cd backend
pytest -v
```


### 5. Frontend (React + TypeScript)

```bash
cd frontend
npm install
npm run dev
```

- App runs at `http://localhost:5173`.

---

## Docker Compose (For local MongoDB)

```bash
docker compose up --build
```

Starts MongoDB on port `27017` and the FastAPI server on port `8000`.

---

## Design Decisions

### 1. Concurrency Safety: Single-Document Atomic Update
Two concurrent requests (e.g., simultaneous withdrawals or buys) must never overwrite each other or drive a balance/holding negative.

- **Choice:** Single-document atomic `find_one_and_update` on `wallets`, storing `balance`, `positions` (`{ quantity, avg_cost, realized_pnl }`), and an optimistic `version` counter in one document.
- **How it works:** Every update includes both a `version` match and DB-level `$gte` guards (`balance >= total` for withdrawals/buys, `positions.<SYMBOL>.quantity >= qty` for sells). If a concurrent request wins first and increments `version`, the losing request gets `None`, retries against fresh state (up to `MAX_RETRIES = 5`), and either succeeds or returns `400 Erros`.

### 2. P&L Calculation: Weighted Average Cost
- **Choice:** Weighted Average Cost.
- **Math:**
  - **Buy:** `new_avg_cost = ((held_qty * avg_cost) + (buy_qty * buy_price)) / (held_qty + buy_qty)`
  - **Sell:** `realized_pnl += (sell_price - avg_cost) * sell_qty` (`avg_cost` stays constant; resets to `0.0` if position is fully closed, while retaining `realized_pnl`).
  - **Unrealized P&L:** `(current_price - avg_cost) * quantity_held` using prices from `PUT /prices/{symbol}` (`0.0` if no market price has been set yet).
  - **Total P&L:** `realized_pnl + unrealized_pnl`.
- **Why over FIFO:** Average Cost maps directly to the per-symbol `avg_cost` summary and updates in O(1) per trade on the wallet document, rather than maintaining and replaying a queue of historical buy lots on every read.

### 3. FE Token Storage
- The JWT and user profile are stored in `localStorage` so sessions survive page refreshes, and the `fetch` wrapper clears them on `401` responses.
- **Trade-off:** `localStorage` is simple for a decoupled SPA + Bearer API (and works seamlessly with Swagger's `HTTPBearer` flow), though in a hardened production setup an `HttpOnly`, `Secure`, `SameSite` cookie is preferred to protect tokens against XSS.

---

## Live Deployment

- **Frontend (Vercel):** https://wallet-plus-ledger.vercel.app/
- **Backend API (Render):** https://wallet-plus-ledger.onrender.com/
- **Swagger Docs:** https://wallet-plus-ledger.onrender.com/docs
