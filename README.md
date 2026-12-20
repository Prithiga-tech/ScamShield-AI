#  ScamShield AI

### Explainable AI-powered Scam & Phishing Detection Platform

ScamShield AI is a full-stack cybersecurity project that helps users assess suspicious messages and URLs using machine learning and transparent rule-based analysis.

It combines a **FastAPI backend**, **scikit-learn machine learning**, and a **React + TypeScript frontend** to provide risk indicators, explainable findings, recommendations, and downloadable PDF reports.

###  Key Features

- **Message Analysis:** Detects suspicious language, urgency, impersonation, payment requests, and other scam indicators.
- **URL Risk Analysis:** Examines URL characteristics without opening or visiting the link.
- **Screenshot Analysis:** Extracts text from uploaded screenshots using OCR for further review.
- **Explainable Results:** Displays detected indicators, evidence, and score components.
- **Machine Learning:** Uses TF-IDF features and Logistic Regression for text classification.
- **Case History:** Stores analysis results locally using SQLite.
- **PDF Reports:** Generates downloadable reports for analysed cases.
- **Dashboard:** Displays analysis activity and model evaluation information.

###  Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | Python, FastAPI |
| Machine Learning | scikit-learn, TF-IDF, Logistic Regression |
| Database | SQLite |
| Screenshot Processing | OCR, Tesseract |
| Reporting | PDF generation |

###  Responsible Risk Assessment

The displayed score ranges from 0 to 100 and is a **heuristic risk score**, combining 60% rule-based analysis and 40% machine learning.

It is not a calibrated probability and should not be interpreted as a definitive verdict. A low score does not guarantee safety, and a high score does not independently prove fraud.

**Privacy-conscious design:** URLs are analysed as text and are never opened by the application.

---

## Prerequisites (Windows)
- Python 3.13 (`py -3.13 --version`)
- Node.js 20.19+ or 22.12+ (`node --version`), required by the current Vite
- Optional, for screenshot OCR: Tesseract (`winget install UB-Mannheim.TesseractOCR`). Without it the screenshot page tells you and lets you paste the text instead.

## 1. Backend (PowerShell terminal 1)
```powershell
cd ScamShieldAI\backend
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m app.ml.train          # trains the starter model and writes real metrics
uvicorn app.main:app --reload --port 8000
```
If activation is blocked: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then activate again.
API docs: http://127.0.0.1:8000/docs

## 2. Frontend (PowerShell terminal 2)
```powershell
cd ScamShieldAI\frontend
npm install
npm run dev
```
Open http://localhost:5173

## 3. Tests
```powershell
# backend (venv active)
cd ScamShieldAI\backend
python -m pytest -q
# frontend
cd ScamShieldAI\frontend
npm test
npm run typecheck
```

## Retraining
```powershell
cd ScamShieldAI\backend
python app\ml\build_starter_dataset.py   # regenerates the starter CSV
python -m app.ml.train --data app\ml\data\starter_dataset.csv
```
To use your own data, supply a CSV with `text` and `label` (1 = scam, 0 = legitimate) columns. Before the model is trained the dashboard shows **Not evaluated** instead of numbers.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness |
| POST | `/api/analyze/message` | `{text, source}` -> score, findings, components, recommendations; saved to history |
| POST | `/api/analyze/url` | `{url}` -> local heuristic findings (never fetches the URL); saved |
| POST | `/api/analyze/image` | multipart `file` (PNG/JPG/WEBP, max 5 MB) -> OCR text for review (nothing saved) |
| GET | `/api/history` | `q`, `type`, `category`, `limit`, `offset` |
| GET | `/api/history/{id}` | Full case detail |
| GET | `/api/metrics` | Dashboard stats, model evaluation, OCR/reputation status |
| GET | `/api/reports/{id}/pdf` | PDF report with limitations disclaimer |

Errors: 422 invalid input (the submitted text is not echoed back), 404 missing case, 413 too large, 415 bad file type, 500 generic safe message.

## How the analysis works
- **Rules** (`backend/app/services/message_rules.py`): urgency, threats, prizes, OTP/PIN/password requests (negated by "do not share"), payment requests, KYC pressure, impersonation, app-install/call lures, secrecy, unrealistic offers, in English and Tamil-English. Triggered weights are combined with a noisy-OR.
- **URL checks** (`url_analyzer.py`): HTTP vs HTTPS (HTTPS is context only), IP hosts, `@` tricks, shorteners, punycode, many subdomains, brand misuse and look-alikes, risky TLDs, keywords, odd ports, embedded redirects.
- **ML** (`backend/app/ml`): word + character TF-IDF with Logistic Regression (served), compared against Linear SVM using 5-fold CV on the training split only; one stratified held-out test split; precision, recall, F1, confusion matrix, false-positive rate, ROC-AUC, Brier score.
- **External reputation**: off by default. To enable Google Safe Browsing set `ENABLE_EXTERNAL_REPUTATION=true` and `SAFE_BROWSING_API_KEY` in `backend/.env`. Doing so sends the analysed URL to Google.

## Privacy
Everything runs locally. History keeps score, findings and a 160-character excerpt (disable with `STORE_INPUT_EXCERPT=false`). Full message text and uploaded images are never stored, and message contents are not logged. No API keys exist in frontend code.

## Known limitations
- The starter dataset is **synthetic** (hand-written, 94 messages). Evaluation figures come from a 24-message test split, have wide uncertainty and likely overstate real performance. Replace it with a licensed corpus for a stronger evaluation.
- Probability calibration is not validated, so outputs are treated as risk indicators.
- Tamil-script coverage is thin; OCR for Tamil needs the `tam` Tesseract language pack.
- Without external reputation, a well-crafted phishing link with a clean structure may score low.

## Troubleshooting
| Problem | Fix |
|---|---|
| `Cannot reach the ScamShield backend` in the UI | Start uvicorn on port 8000, or set `VITE_API_BASE_URL` in `frontend\.env` |
| Browser console CORS error | Open the app at `http://localhost:5173` or `http://127.0.0.1:5173`, or add your origin to `FRONTEND_ORIGINS` in `backend\.env`, then restart uvicorn |
| `Model files not found` | Run `python -m app.ml.train` |
| Port 8000 or 5173 busy | `netstat -ano \| findstr :8000`, then `taskkill /PID <id> /F` |
| `pip install` fails on Python 3.13 | `pip install --upgrade pip`, retry, and note the package name |
| OCR unavailable | Install Tesseract, or set `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe` in `backend\.env` |
| Model load error after upgrading scikit-learn | Retrain with `python -m app.ml.train` |

## Project Team
- Prithiga-tech
- Nithya
