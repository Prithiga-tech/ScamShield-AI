# ScamShield AI

### Explainable Intelligence for Scam and Phishing Detection

ScamShield AI is an AI-powered scam and phishing analysis platform that combines machine learning with transparent rule-based detection to identify potentially deceptive messages, suspicious URLs, and phishing screenshots.

Unlike conventional binary detection systems, ScamShield AI focuses on explainability. It provides a heuristic risk score, identifies suspicious indicators, and presents actionable recommendations to help users make informed security decisions.

The system is designed around three principles: **Transparency, Privacy, and Responsible Intelligence.**

---

## Project Overview

Online scams increasingly exploit human behavior through urgency, impersonation, financial manipulation, and deceptive communication.

ScamShield AI addresses this challenge through a hybrid detection engine that combines interpretable security rules with machine learning.

The platform analyzes submitted content and explains the indicators contributing to its risk assessment rather than presenting an unexplained prediction.

## Key Features

| Feature | Description |
|---|---|
| Message Analysis | Identifies suspicious language, social engineering patterns, and credential requests. |
| URL Intelligence | Examines suspicious URL structures without visiting external websites. |
| Screenshot Analysis | Extracts text from uploaded screenshots using OCR. |
| Hybrid Detection | Combines rule-based intelligence and machine learning. |
| Explainable Risk Scoring | Generates a 0–100 heuristic risk score with supporting findings. |
| Analysis History | Maintains searchable analysis records using SQLite. |
| PDF Reporting | Generates downloadable reports with analysis findings. |
| Model Evaluation | Displays machine learning performance metrics. |

## Application Preview

### Dashboard

<img width="1897" height="741" alt="Screenshot 2026-12-20 165705" src="https://github.com/user-attachments/assets/26c0520f-709a-48f1-8aca-e6e2e37af3a2" />

### Message Analysis

<img width="1890" height="837" alt="Screenshot 2026-12-20 165847" src="https://github.com/user-attachments/assets/ed889976-dbcf-41a4-b9f2-99536e5969cc" />

### URL Analysis

<img width="1897" height="860" alt="Screenshot 2026-12-20 170001" src="https://github.com/user-attachments/assets/cdd33d6f-e557-4c65-926e-b93de271a678" />

### Screenshot Analysis

<img width="1732" height="477" alt="Screenshot 2026-12-20 170051" src="https://github.com/user-attachments/assets/5316384b-908f-4fdf-b428-45bd0f469648" />

## How It Works

ScamShield AI uses a hybrid detection approach.

```text
              USER INPUT
                   |
          +--------+--------+
          |        |        |
          v        v        v
        MESSAGE   URL     SCREENSHOT
          |        |        |
          v        v        v
       MESSAGE   URL       OCR
       ANALYSIS ANALYSIS EXTRACTION
          |        |        |
          +--------+--------+
                   |
                   v
            HYBRID ENGINE
                   |
          +--------+--------+
          |                 |
          v                 v
       RULE ENGINE       ML MODEL
          60%               40%
          |                 |
          +--------+--------+
                   |
                   v
           RISK ASSESSMENT
                   |
                   v
         FINDINGS AND INSIGHTS
                   |
                   v
          USER RECOMMENDATIONS
```

### Hybrid Risk Assessment

The system combines two detection components:

- **60% Rule-Based Detection:** Transparent, weighted rules identify known scam and social engineering patterns.
- **40% Machine Learning:** A Logistic Regression classifier evaluates word-level and character-level TF-IDF features.

The final output is a heuristic risk score between 0 and 100.

**Important:** The score is not a calibrated probability. A low score does not guarantee safety, and a high score does not independently prove fraud.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Build Tool | Vite |
| Programming Language | TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Machine Learning | scikit-learn |
| Feature Extraction | Word and Character TF-IDF |
| Classification | Logistic Regression |
| Model Comparison | Linear SVM |
| Database | SQLite |
| OCR | Tesseract |
| Reporting | PDF generation |

## Project Structure

```text
ScamShieldAI/
│
├── backend/
│   ├── app/
│   │   ├── ml/
│   │   ├── services/
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── vite.config.ts
│
├── docs/
│   └── DOCUMENTATION.md
│   |--- Screenshots
|
├── README.md
├── .gitignore
└── LICENSE
```

*The directory structure above highlights the main project components.*

## Getting Started

### Prerequisites

- Python 3.13
- Node.js 20.19+ or 22.12+
- npm
- Tesseract OCR (optional)

### Backend

```powershell
cd ScamShieldAI\backend

py -3.13 -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt

Copy-Item .env.example .env

python -m app.ml.train

uvicorn app.main:app --reload --port 8000
```

### Frontend

Open a second terminal:

```powershell
cd ScamShieldAI\frontend

npm install

npm run dev
```

Access the application:

**Frontend:** http://localhost:5173

**Backend API:** http://127.0.0.1:8000

**API Documentation:** http://127.0.0.1:8000/docs

For complete installation instructions, troubleshooting, and testing procedures, refer to the [Technical Documentation](docs/DOCUMENTATION.md).

## Machine Learning Approach

The machine learning pipeline uses:

- Word-level TF-IDF feature extraction.
- Character-level TF-IDF feature extraction.
- Logistic Regression for deployed classification.
- Linear SVM for model comparison.
- Five-fold cross-validation on the training split.
- A stratified held-out test split.

Model evaluation includes:

- Precision
- Recall
- F1-score
- Confusion Matrix
- False-Positive Rate
- ROC-AUC
- Brier Score

### Dataset

The project currently includes a synthetic starter dataset containing 94 hand-written messages.

The dataset supports initial development and testing, but it is not sufficiently representative to establish real-world detection performance.

See [Machine Learning Methodology](docs/DOCUMENTATION.md#4-machine-learning-methodology) for details.

## Privacy and Security

Privacy is an important design consideration.

- Message contents are not logged.
- Full submitted messages are not permanently stored.
- Uploaded screenshots are not permanently stored.
- Analysis history stores findings, scores, and a configurable short text excerpt.
- Submitted URLs are analyzed as text and are never automatically opened.
- External reputation checking is disabled by default.
- API keys are maintained in backend environment variables.

Optional Google Safe Browsing integration can be enabled through backend configuration. When enabled, submitted URLs are sent to Google for reputation checking.

## Testing

Backend:

```powershell
cd backend
python -m pytest -q
```

Frontend:

```powershell
cd frontend
npm test
npm run typecheck
```

## Documentation

Explore the complete technical documentation:

| Document | Description |
|---|---|
| [Installation and Setup](docs/DOCUMENTATION.md#1-installation-guide) | Environment setup and execution |
| [System Architecture](docs/DOCUMENTATION.md#2-system-architecture) | Application architecture and workflow |
| [API Documentation](docs/DOCUMENTATION.md#3-api-documentation) | REST API endpoints and functionality |
| [ML Methodology](docs/DOCUMENTATION.md#4-machine-learning-methodology) | Detection algorithms and evaluation |
| [Privacy and Security](docs/DOCUMENTATION.md#5-privacy-and-security) | Data handling and security practices |
| [Limitations and Future Improvements](docs/DOCUMENTATION.md#6-limitations-and-future-improvements) | Current limitations and development directions |

## Limitations

ScamShield AI is an experimental decision-support application.

Current limitations include:

- Small synthetic training dataset.
- Limited held-out evaluation data.
- Unvalidated probability calibration.
- Limited Tamil-script detection coverage.
- OCR performance depends on image quality and installed language packs.
- Sophisticated phishing URLs may evade structural checks without external reputation services.

The system does not guarantee the detection of every scam or phishing attempt.

Users should independently verify sensitive requests through official communication channels.

## Future Development

Potential development directions include:

- Expanded Tamil and multilingual scam detection.
- Larger and more representative training datasets.
- Improved model validation and probability calibration.
- Advanced phishing domain intelligence.
- Enhanced regional-language OCR.
- More detailed explainability and detection insights.
- Continuous model evaluation against emerging scam patterns.

## Project Objective

ScamShield AI explores how machine learning and interpretable security rules can work together to make digital threat detection more understandable.

Its central objective is to move beyond simple classification and provide meaningful explanations behind potential security threats.

**Identify the indicators. Understand the risk. Make informed decisions.**

## Project Team
- Prithiga - tech
- Nithya

---

## License

This project is distributed under the license specified in the repository's `LICENSE` file.
