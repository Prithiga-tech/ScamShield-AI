# ScamShield AI – Technical Documentation

**Project:** ScamShield AI  
**Category:** AI-Powered Scam and Phishing Detection  
**Backend:** Python, FastAPI, scikit-learn  
**Frontend:** React, Vite, TypeScript, Tailwind CSS  
**Database:** SQLite

---

# 1. Installation Guide

This section explains how to configure and run ScamShield AI on a Windows environment.

## 1.1 Prerequisites

Install the following software before starting:

| Software | Requirement |
|---|---|
| Python | 3.13 |
| Node.js | 20.19+ or 22.12+ |
| npm | Included with Node.js |
| Git | Recommended |
| Tesseract OCR | Optional |

Verify the installations:

```powershell
py -3.13 --version
node --version
npm --version
git --version
```

## 1.2 Backend Installation

Open PowerShell and navigate to the backend directory.

```powershell
cd ScamShieldAI\backend
```

Create a Python virtual environment:

```powershell
py -3.13 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Install the dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create the environment configuration file:

```powershell
Copy-Item .env.example .env
```

Train the starter machine learning model:

```powershell
python -m app.ml.train
```

Start the FastAPI server:

```powershell
uvicorn app.main:app --reload --port 8000
```

Backend API documentation:

http://127.0.0.1:8000/docs

## 1.3 Frontend Installation

Open a second PowerShell terminal.

Navigate to the frontend directory:

```powershell
cd ScamShieldAI\frontend
```

Install dependencies:

```powershell
npm install
```

Start the development server:

```powershell
npm run dev
```

Open the application:

http://localhost:5173

## 1.4 Optional OCR Installation

ScamShield AI uses Tesseract OCR to extract text from uploaded screenshots.

Install Tesseract:

```powershell
winget install UB-Mannheim.TesseractOCR
```

If Tesseract is not detected automatically, configure its executable path in the backend environment file:

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

Without Tesseract, users can still manually paste text for analysis.

For Tamil-script OCR, install the appropriate Tesseract Tamil language data (`tam`).

## 1.5 Running Tests

Backend tests:

```powershell
cd ScamShieldAI\backend
python -m pytest -q
```

Frontend tests:

```powershell
cd ScamShieldAI\frontend
npm test
```

TypeScript validation:

```powershell
npm run typecheck
```

---

# 2. System Architecture

## 2.1 Architecture Overview

ScamShield AI follows a client-server architecture.

The React frontend communicates with the FastAPI backend through REST API endpoints. The backend processes submitted content using rule-based detection, machine learning, and URL analysis services.

SQLite stores analysis history, while the reporting module generates downloadable PDF reports.

## 2.2 System Workflow

```text
             USER INPUT
                  |
                  v
          REACT FRONTEND
                  |
                  v
           FASTAPI BACKEND
                  |
         +--------+--------+
         |        |        |
         v        v        v
      MESSAGE    URL      IMAGE
      ANALYSIS  ANALYSIS   OCR
         |        |        |
         +--------+--------+
                  |
                  v
          DETECTION ENGINE
                  |
         +--------+--------+
         |                 |
         v                 v
     RULE ENGINE       ML MODEL
       (60%)             (40%)
         |                 |
         +--------+--------+
                  |
                  v
          RISK ASSESSMENT
                  |
         +--------+--------+
         |                 |
         v                 v
    EXPLANATIONS       RECOMMENDATIONS
         |
         v
    SQLITE HISTORY
         |
         v
      PDF REPORTS
```

## 2.3 Frontend Architecture

The frontend is developed using:

- React for component-based user interfaces.
- TypeScript for type safety.
- Vite for development and build tooling.
- Tailwind CSS for styling.

The frontend provides the following modules:

| Module | Responsibility |
|---|---|
| Dashboard | Displays analysis activity and model metrics |
| Message Analyzer | Accepts and analyzes suspicious messages |
| URL Analyzer | Evaluates suspicious URL structures |
| Screenshot Analyzer | Uploads images for OCR extraction |
| History | Displays previous analysis records |
| PDF Reports | Provides downloadable case reports |

## 2.4 Backend Architecture

The backend uses FastAPI to expose REST API endpoints.

Its responsibilities include:

- Input validation.
- Message analysis.
- URL heuristic analysis.
- Image text extraction.
- Machine learning inference.
- Risk score generation.
- SQLite history management.
- PDF report generation.
- Dashboard metrics.

The detection logic and ML components are maintained separately to improve modularity and maintainability.

## 2.5 Database Architecture

SQLite is used for local analysis history.

The application stores analysis information such as:

- Case identifiers.
- Analysis type.
- Risk score.
- Detection findings.
- Recommendations.
- A configurable 160-character text excerpt.

Full message content and uploaded images are not permanently stored.

The database is intended for local application history rather than large-scale distributed storage.

---

# 3. API Documentation

The backend exposes REST API endpoints through FastAPI.

**Base URL:**

```text
http://127.0.0.1:8000
```

## 3.1 Health Check

**Endpoint:**

```http
GET /health
```

Purpose:

Checks whether the backend service is running.

## 3.2 Message Analysis

**Endpoint:**

```http
POST /api/analyze/message
```

Purpose:

Analyzes submitted message content using rule-based detection and the trained ML model.

Example request:

```json
{
  "text": "Your bank account will be blocked. Verify your OTP immediately.",
  "source": "manual"
}
```

The response contains the risk score, findings, detection components, and recommendations.

Successful analysis is saved to history.

## 3.3 URL Analysis

**Endpoint:**

```http
POST /api/analyze/url
```

Purpose:

Examines URL characteristics for potentially suspicious indicators.

Example request:

```json
{
  "url": "http://example.com/login"
}
```

The URL is analyzed as text. The backend does not automatically visit or open it.

Successful analysis is saved to history.

## 3.4 Screenshot Analysis

**Endpoint:**

```http
POST /api/analyze/image
```

Purpose:

Accepts an image and extracts its text using OCR.

Request format:

```text
multipart/form-data
```

Supported formats:

- PNG
- JPG
- WEBP

Maximum upload size: 5 MB.

Extracted text is returned for review. Uploaded images and extracted content are not permanently saved.

## 3.5 Analysis History

**Endpoint:**

```http
GET /api/history
```

Supported query parameters:

| Parameter | Purpose |
|---|---|
| `q` | Search history |
| `type` | Filter by analysis type |
| `category` | Filter by category |
| `limit` | Maximum records |
| `offset` | Pagination offset |

## 3.6 Individual Case Details

**Endpoint:**

```http
GET /api/history/{id}
```

Purpose:

Retrieves the full stored analysis details for a specific case.

## 3.7 Dashboard Metrics

**Endpoint:**

```http
GET /api/metrics
```

Purpose:

Provides dashboard statistics, model evaluation information, OCR availability, and external reputation status.

## 3.8 PDF Report Generation

**Endpoint:**

```http
GET /api/reports/{id}/pdf
```

Purpose:

Generates a downloadable PDF report for an existing analysis case.

Reports include analysis findings and an appropriate limitations disclaimer.

## 3.9 Error Handling

| Status Code | Description |
|---|---|
| 404 | Requested case not found |
| 413 | Uploaded file exceeds size limit |
| 415 | Unsupported image format |
| 422 | Invalid input |
| 500 | Generic server error |

The API avoids echoing submitted message text in validation errors.

---

# 4. Machine Learning Methodology

## 4.1 Hybrid Detection Approach

ScamShield AI uses a hybrid detection approach that combines transparent rule-based intelligence with machine learning.

The system uses two complementary components:

1. Rule-based detection.
2. Machine learning classification.

The final heuristic score combines both components using a 60:40 weighting.

## 4.2 Rule-Based Detection

The rule engine identifies suspicious patterns in submitted messages.

The detection rules examine:

- Urgency and pressure.
- Threatening language.
- Prize and reward claims.
- OTP, PIN, and password requests.
- Payment instructions.
- KYC verification pressure.
- Brand impersonation.
- Suspicious application installation requests.
- Callback instructions.
- Secrecy requests.
- Unrealistic offers.

Negation handling is also implemented for selected patterns, such as instructions telling users not to share their OTP.

Detection rules support English and selected Tamil-English expressions.

Triggered rule weights are combined using a noisy-OR approach.

## 4.3 URL Analysis

The URL analyzer examines structural characteristics without opening external links.

Its checks include:

- HTTP and HTTPS protocols.
- IP-based hostnames.
- URL shorteners.
- Punycode.
- Excessive subdomains.
- Brand misuse and look-alike domains.
- Risky top-level domains.
- Suspicious keywords.
- Unusual ports.
- Embedded redirects.

HTTPS is treated as contextual information, not proof that a website is trustworthy.

## 4.4 Feature Extraction

The ML pipeline uses TF-IDF feature extraction.

Two feature representations are used:

**Word-level TF-IDF**

Identifies suspicious words and combinations of terms.

**Character-level TF-IDF**

Captures character patterns, spelling variations, and potentially deceptive text structures.

Combining both representations helps the classifier recognize patterns that may not be captured by word-level features alone.

## 4.5 Machine Learning Models

### Logistic Regression

Logistic Regression is the deployed classification model.

It is used because it provides an efficient baseline for text classification and works with sparse TF-IDF representations.

### Linear Support Vector Machine

Linear SVM is used as a comparison model during evaluation.

It is compared with Logistic Regression using five-fold cross-validation on the training split.

The deployed model remains Logistic Regression.

## 4.6 Hybrid Risk Scoring

The final heuristic risk score is based on:

| Component | Weight |
|---|---:|
| Rule-Based Detection | 60% |
| Machine Learning | 40% |

Conceptually:

```text
Final Risk Score =
(Rule Score × 0.60) +
(ML Score × 0.40)
```

The score is represented on a 0–100 scale.

**Important:** This is a heuristic risk score, not a calibrated probability of fraud.

The application does not claim that a message is definitely safe or fraudulent.

## 4.7 Model Evaluation

The training pipeline evaluates model performance using:

- Precision.
- Recall.
- F1-score.
- Confusion matrix.
- False-positive rate.
- ROC-AUC.
- Brier score.

The evaluation process uses:

- Five-fold cross-validation on the training split.
- One stratified held-out test split.

The held-out test set is separate from the cross-validation process.

## 4.8 Dataset Description

The project includes a synthetic starter dataset containing 94 hand-written messages.

Each record contains:

| Column | Description |
|---|---|
| `text` | Message content |
| `label` | Classification label |

Label definitions:

- `1` = Scam.
- `0` = Legitimate.

The dataset is intended for initial development and testing.

Its small size and synthetic nature limit the reliability and generalizability of evaluation results.

## 4.9 Model Retraining

To regenerate the starter dataset:

```powershell
cd ScamShieldAI\backend

python app\ml\build_starter_dataset.py
```

To retrain the model:

```powershell
python -m app.ml.train --data app\ml\data\starter_dataset.csv
```

Custom datasets can be supplied as CSV files containing the required `text` and `label` columns.

---

# 5. Privacy and Security

## 5.1 Local-First Processing

ScamShield AI is designed to process submitted information locally.

The frontend communicates with the locally running backend, and analysis history is maintained using SQLite.

External reputation checking is disabled by default.

## 5.2 Message Privacy

The application does not permanently store full submitted message content.

Instead, history stores analysis findings, risk scores, and a configurable excerpt of up to 160 characters.

Message contents are not logged.

The excerpt can be disabled using:

```env
STORE_INPUT_EXCERPT=false
```

## 5.3 Screenshot Privacy

Uploaded images are processed for OCR text extraction.

The application does not permanently store uploaded screenshots.

Extracted content is returned for user review rather than automatically saved as an analysis case.

## 5.4 URL Analysis Safety

Submitted URLs are analyzed as text.

The application does not automatically:

- Open submitted links.
- Visit external websites.
- Execute website scripts.
- Download website content.

This reduces exposure to potentially malicious external websites during URL analysis.

## 5.5 External Reputation Integration

Google Safe Browsing integration is optional.

To enable it, configure the backend `.env` file:

```env
ENABLE_EXTERNAL_REPUTATION=true
SAFE_BROWSING_API_KEY=your_api_key
```

When enabled, the analyzed URL is sent to Google for reputation checking.

Users should understand that enabling this feature changes the application's local-only data processing behavior.

## 5.6 API Key Protection

API keys must remain in backend environment variables.

They should never be:

- Hardcoded into source code.
- Exposed in frontend code.
- Committed to public GitHub repositories.
- Included in screenshots or documentation examples.

The `.env` file should be excluded through `.gitignore`.

---

# 6. Limitations and Future Improvements

## 6.1 Current Limitations

### Synthetic Dataset

The starter dataset contains only 94 synthetic messages.

Its evaluation results are based on a 24-message held-out test split and have substantial uncertainty.

The results may overstate real-world performance.

A larger, licensed, representative dataset is required for stronger evaluation.

### Probability Calibration

The model's probabilities have not been validated through a calibration study.

Therefore, the displayed score is treated as a heuristic risk indicator rather than a statistical probability.

### Tamil Language Support

The current detection rules include selected Tamil-English expressions.

However, Tamil-script coverage is limited.

Additional multilingual datasets and language-aware processing are needed.

### OCR Limitations

OCR accuracy depends on:

- Screenshot resolution.
- Text clarity.
- Font size.
- Image quality.
- Installed language packs.

Tamil OCR requires the appropriate Tesseract language data.

### URL Reputation Limitations

Without external reputation services, some sophisticated phishing links may not be detected through structural checks alone.

A clean-looking URL is not necessarily trustworthy.

## 6.2 Future Improvements

Potential improvements include:

1. Expanding multilingual scam detection, especially Tamil.
2. Training on larger and more representative datasets.
3. Improving model evaluation and probability calibration.
4. Adding more advanced domain reputation intelligence.
5. Improving screenshot OCR for regional languages.
6. Enhancing explainability through detailed feature-level insights.
7. Adding additional security checks for phishing patterns.
8. Introducing continuous model evaluation against emerging scam techniques.

These improvements are potential development directions rather than currently implemented features.

## 6.3 Responsible Use

ScamShield AI is an experimental decision-support application.

It should not be treated as a replacement for professional security tools, financial verification procedures, or human judgment.

A low score does not guarantee safety.

A high score does not independently establish fraud.

Users should verify sensitive requests through official communication channels before taking action.

---

# Conclusion

ScamShield AI demonstrates how interpretable security rules and machine learning can be combined to support explainable scam and phishing analysis.

The project emphasizes three principles:

**Transparency:** Explain why suspicious indicators were detected.

**Privacy:** Minimize unnecessary storage and avoid automatically opening submitted URLs.

**Responsible Intelligence:** Present risk indicators without claiming certainty.

The central objective is to move beyond simple scam classification and make digital threat assessment more understandable and actionable.
