# VulnScope frontend

Next.js 16 app (App Router) with React 19, TypeScript and Tailwind CSS 4. It contains the scanner, the practice area and the dashboards.

## Run it

```bash
npm install
npm run dev
```

Open <http://localhost:3000>. The backend must be running at <http://localhost:8000> (see the [root README](../README.md#run-it-locally)).

## Scripts

| Command | What it does |
|---|---|
| `npm run dev` | Development server |
| `npm run build` / `npm start` | Production build and server |
| `npm run lint` | ESLint |
| `npx tsc --noEmit` | Type check |
| `npm test` | Vitest and Testing Library tests |

## Pages

| Route | Page |
|---|---|
| `/` | Home |
| `/scan` | Code editor, language switch, findings and *Explain this issue* |
| `/practice` | Exercise list, editor and *Check my fix* |
| `/dashboard` | Statistics, repeated mistakes and recommendations |
| `/teacher` | Class overview (teacher accounts only) |
| `/login`, `/register` | Accounts, with a show/hide password button |

## Configuration

| Variable | Meaning |
|---|---|
| `NEXT_PUBLIC_API_URL` | Where the browser sends API calls. Default `http://localhost:8000`. Set it to `/api` when the site proxies to the backend. |
| `BACKEND_URL` | Build-time only. When set, `next.config.ts` forwards `/api/*` to this address so login cookies stay first-party. |

## Structure

```
src/
├── app/            pages, global styles and design tokens (globals.css)
├── components/     Navbar, CodeEditor (Monaco), PasswordInput
├── lib/            API client, severity helpers, user helpers
└── __tests__/      component and page tests
```

Fonts (Archivo, Inter, JetBrains Mono) are loaded with `next/font`, so the first build needs internet access.
