# 🎨 Secure U — Frontend

This is the Next.js 16 frontend interface for **Secure U** (SiteX), built with React 19, TypeScript, Lucide React icons, and a custom CSS design system.

> 📌 **For full project documentation and contribution guidelines, see the root [README.md](../README.md) and [CONTRIBUTING.md](../CONTRIBUTING.md).**

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
npm install
```

### 2. Environment Setup
Create a `.env.local` file in this directory:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

### 3. Run Development Server
```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## 📂 Directory Overview

```
frontend/
├── src/
│   ├── app/                # Next.js App Router layout and pages
│   │   ├── globals.css     # Global styles & design system tokens
│   │   ├── layout.tsx      # Root HTML layout & fonts
│   │   └── page.tsx        # Main homepage & scanner UI
│   ├── components/         # Modular UI components
│   │   ├── DNSInfo.tsx        # DNS record inspector widget
│   │   ├── ExplanationBox.tsx # AI/Detailed issue explanation box
│   │   ├── ExportButton.tsx   # PDF/Image/JSON exporter
│   │   ├── MistakeCard.tsx    # Interactive mistake card with fix code tabs
│   │   ├── Performance.tsx    # PageSpeed & web performance metrics
│   │   ├── ProgressBar.tsx    # Real-time scan progress bar
│   │   ├── ScoreCard.tsx      # Security score display
│   │   └── TechStack.tsx      # Tech stack detection cards
│   └── lib/
│       └── api.ts             # Backend REST API client & status polling
├── package.json
└── tsconfig.json
```

---

## 🛠️ Scripts

- `npm run dev` — Starts Next.js development server
- `npm run build` — Builds production bundle
- `npm run start` — Starts production server
- `npm run lint` — Runs ESLint checks
