# Contributing to Secure U 🛡️

First off, thank you for considering contributing to **Secure U**! It's contributors like you that make Secure U a powerful tool for developers and security enthusiasts worldwide.

This document provides guidelines and step-by-step workflows for contributing code, reporting bugs, suggesting features, and extending our audit engine.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Local Development Setup](#local-development-setup)
- [Adding New Features & Scanners](#adding-new-features--scanners)
  - [1. How to Add a New Mistake Rule](#1-how-to-add-a-new-mistake-rule)
  - [2. How to Add a Tech Stack Signature](#2-how-to-add-a-tech-stack-signature)
  - [3. How to Add a New Scanner Module](#3-how-to-add-a-new-scanner-module)
- [Frontend Development](#frontend-development)
- [Commit & Git Branch Guidelines](#commit--git-branch-guidelines)
- [Submitting a Pull Request](#submitting-a-pull-request)

---

## Code of Conduct

We are committed to providing a welcoming, inclusive, and harassment-free environment for everyone. Please be respectful, constructive, and helpful when interacting with maintainers and fellow contributors.

---

## How Can I Contribute?

### 🐛 Reporting Bugs
- Search existing GitHub Issues before opening a new one to avoid duplicates.
- Clearly describe the issue, steps to reproduce, expected vs actual behavior, and include logs/screenshots if applicable.

### 💡 Proposing Features
- Open an Issue with the `feature request` tag.
- Outline the proposed functionality, why it would benefit users, and potential implementation approaches.

### 🛠️ Submitting Code
- Pick an existing open issue or open a new issue describing what you plan to work on.
- Fork the repository, work on a topic branch, and submit a PR!

---

## Local Development Setup

### 1. Prerequisites
- **Git** installed on your system.
- **Python 3.10+** (with `pip` and `venv`).
- **Node.js 18+** & `npm`.

### 2. Repository Setup
```bash
# Fork the repo on GitHub, then clone your fork:
git clone https://github.com/YOUR-USERNAME/secure-u.git
cd secure-u

# Set upstream remote
git remote add upstream https://github.com/souvik-samanta/secure-u.git
```

### 3. Backend Setup (FastAPI)
```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file from root template
cp ../.env.example .env

# Run FastAPI server
uvicorn app.main:app --reload --port 8000
```
Verify the backend is running at `http://localhost:8000` and interactive documentation is available at `http://localhost:8000/docs`.

### 4. Frontend Setup (Next.js)
```bash
cd frontend

# Install Node modules
npm install

# Create environment configuration file
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local

# Run Next.js server
npm run dev
```
Verify the frontend is running at `http://localhost:3000`.

---

## Adding New Features & Scanners

The core strength of Secure U is its extensibility. Below are guides for the most common contributor tasks:

---

### 1. How to Add a New Mistake Rule

Mistake rules analyze raw scan data and raise actionable issues with fix snippets. All rules live in [`backend/app/analyzers/mistake_rules.py`](file:///Users/souvik/Project/Secure%20U/backend/app/analyzers/mistake_rules.py).

#### Step-by-Step:
1. Open [`backend/app/analyzers/mistake_rules.py`](file:///Users/souvik/Project/Secure%20U/backend/app/analyzers/mistake_rules.py).
2. Define your rule logic in the rule dictionary or evaluator function.
3. Include all required fields:
   - `id`: Unique identifier (e.g., `SEC-015`, `PERF-008`).
   - `title`: Short summary of the mistake.
   - `category`: `security` | `performance` | `dns` | `seo_a11y`.
   - `severity`: `critical` | `high` | `medium` | `low` | `info`.
   - `score_impact`: Numeric score reduction (1-20).
   - `proof`: Dynamic evidence string extracted from scan results.
   - `explanation`: Detailed explanation of why this matters.
   - `fix_code`: Dictionary of framework fix code snippets (Nginx, Apache, Next.js, Cloudflare, etc.).

#### Example Rule Definition:
```python
{
    "id": "SEC-015",
    "title": "Missing Permissions-Policy Header",
    "category": "security",
    "severity": "low",
    "score_impact": 5,
    "condition": lambda data: "permissions-policy" not in data.get("security", {}).get("headers", {}),
    "proof": "Header 'Permissions-Policy' was not found in HTTP response headers.",
    "explanation": "Permissions-Policy allows site owners to restrict browser features like camera, microphone, and geolocation.",
    "fix_code": {
        "Nginx": "add_header Permissions-Policy \"camera=(), microphone=(), geolocation=()\" always;",
        "Apache": "Header always set Permissions-Policy \"camera=(), microphone=(), geolocation=()\"",
        "Next.js": "// next.config.js\n{ key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' }"
    }
}
```

---

### 2. How to Add a Tech Stack Signature

Tech stack detection rules live in [`backend/app/scanners/tech_stack.py`](file:///Users/souvik/Project/Secure%20U/backend/app/scanners/tech_stack.py).

To add a new signature (e.g., detecting TailwindCSS, Supabase, or Redis):

1. Open [`backend/app/scanners/tech_stack.py`](file:///Users/souvik/Project/Secure%20U/backend/app/scanners/tech_stack.py).
2. Add a new signature definition:
   ```python
   {
       "name": "Tailwind CSS",
       "category": "CSS Framework",
       "icon": "wind",
       "detect_headers": {},
       "detect_html": [r"tailwind", r"cdn\.tailwindcss\.com"],
       "detect_cookies": []
   }
   ```

---

### 3. How to Add a New Scanner Module

If you are adding a completely new audit category (e.g., SSL Certificate Expiry or API Security Scanner):

1. Create a new file in `backend/app/scanners/` (e.g., `ssl_scanner.py`).
2. Implement an async function that accepts the target domain/URL and returns a structured dictionary:
   ```python
   async def scan_ssl(domain: str) -> dict:
       # Async scanner logic using httpx or ssl module
       return {"certificate_valid": True, "issuer": "Let's Encrypt"}
   ```
3. Import and trigger your scanner in [`backend/app/api/routes/scan.py`](file:///Users/souvik/Project/Secure%20U/backend/app/api/routes/scan.py).

---

## Frontend Development

The frontend is built with Next.js 16 (App Router) and TypeScript.

### Component Guidelines:
- Place UI components inside [`frontend/src/components/`](file:///Users/souvik/Project/Secure%20U/frontend/src/components).
- Ensure components are fully responsive and accessible.
- Maintain consistency with our dark mode color palette:
  - Backgrounds: Dark slate/cyan tinted canvas (`#0b0f19`, `#111827`)
  - Accent / Primary: Cyan (`#06b6d4`), Violet (`#8b5cf6`), Amber (`#f59e0b`), Emerald (`#10b981`)
- Use Lucide icons from `lucide-react`.

---

## Commit & Git Branch Guidelines

### Branch Naming
Create descriptive branch names based on the type of change:
- `feat/add-ssl-certificate-scanner`
- `fix/cors-parsing-issue`
- `docs/update-readme-setup`
- `refactor/mistake-finder-scoring`

### Commit Message Format
Follow conventional commit styles:
- `feat: add Permissions-Policy header detection rule`
- `fix: handle timeouts gracefully in DNS scanner`
- `docs: add code snippets to CONTRIBUTING.md`
- `style: refine mistake card layout on mobile screens`

---

## Submitting a Pull Request

1. **Rebase with Upstream**: Make sure your branch is up to date with `main`:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```
2. **Push to Your Fork**:
   ```bash
   git push origin feat/your-feature-name
   ```
3. **Open a PR**:
   - Go to the original repository on GitHub and click **Compare & pull request**.
   - Provide a clear title and description of your changes.
   - Reference any related issues (e.g., `Closes #42`).
4. **Review & Merge**: Maintainers will review your PR and provide feedback!

---

## Questions or Need Help?

If you need help or have questions while contributing, feel free to open a discussion on GitHub Issues.

Happy Hacking! 🚀
