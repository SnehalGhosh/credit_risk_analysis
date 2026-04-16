# 🎯 FinSight Analytics: Credit Risk Pipeline

An end-to-end Machine Learning web application designed to assess the creditworthiness of loan applicants. FinSight Analytics automatically processes financial datasets, handles class imbalances using SMOTE, trains multiple classification models simultaneously, and provides deep model explainability using SHAP.

## 🚀 Live Demo & Screenshots
*(Replace these placeholders with actual screenshots of your application)*
- [Dashboard & SHAP Explainability Graph]
- [Architecture & SMOTE Modeling Page]

---

## 📖 Project Overview
In the financial sector, machine learning models like XGBoost are highly accurate but often act as "Black Boxes." Regulators and stakeholders demand to know *why* an applicant was denied or approved. 

FinSight solves this by pairing a robust predictive pipeline with **SHAP (SHapley Additive exPlanations)**. The application allows users to upload raw credit data (e.g., the UCI Credit Card dataset) and instantly generates a comprehensive intelligence report comparing algorithmic performance and detailing the exact variables driving the AI's decisions.

---

## ✨ Key Features
- **Automated "Sledgehammer" Data Cleaning:** Automatically detects target variables, imputes missing values with medians, drops high-cardinality noise, and performs One-Hot Encoding on categorical text.
- **Imbalance Handling:** Utilizes **SMOTE** (Synthetic Minority Over-sampling Technique) to synthetically balance the dataset, preventing the AI from becoming biased toward the majority "Paid" class.
- **Concurrent Algorithmic Training:** Trains and evaluates three distinct models simultaneously:
  - Logistic Regression (Baseline)
  - Random Forest Classifier (Ensemble Bagging)
  - XGBoost (Extreme Gradient Boosting)
- **Visual Explainability (XAI):** Generates real-time Confusion Matrices, ROC Curves, and SHAP Feature Importance plots natively in Python and beams them to the frontend via sandboxed Base64 encoding.
- **Single Page Application (SPA):** Smooth, refresh-free navigation powered by Vanilla JavaScript and dynamic DOM injection.

---

## 🛠️ Tech Stack

### Frontend Architecture
- **Language:** Vanilla JavaScript (ES6+)
- **Styling:** Tailwind CSS (via CDN)
- **Data Visualization:** Chart.js (for conceptual modeling graphs)
- **Architecture:** Component-based SPA (Single Page Application)

### Backend Architecture
- **Language:** Python 3.x
- **Framework:** Flask & REST APIs
- **Middleware:** Flask-CORS

### Machine Learning & Data Science
- **Data Manipulation:** Pandas, NumPy
- **Machine Learning:** Scikit-Learn, XGBoost
- **Imbalance Handling:** Imbalanced-Learn (SMOTE)
- **Explainability (XAI):** SHAP
- **Graphics Generation:** Matplotlib (Agg backend), Seaborn

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.8+ installed on your machine.
- VS Code with the **Live Server** extension installed.

### 1. Clone the Repository
git clone [https://github.com/yourusername/finsight-analytics.git](https://github.com/yourusername/finsight-analytics.git)
cd finsight-analytics

2. Setup the Python Backend
Open a terminal and navigate to the backend folder:

cd backend
Install the required data science and server libraries:

pip install flask flask-cors pandas numpy scikit-learn xgboost imbalanced-learn shap matplotlib seaborn
Start the Flask server (It will run on Port 5001 to avoid system conflicts):

python app.py
3. Start the Frontend
Open the project folder in VS Code.

Navigate to frontend/index.html.

Right-click the file and select "Open with Live Server".

The application will open in your browser (typically on http://127.0.0.1:5500).

📊 Usage Instructions
Navigate to the Data Upload & Execution tab.

Click the upload area and select a valid CSV financial dataset (e.g., customer_data.csv or the UCI_Credit_Card.csv).

Click Analyze Dataset.

The backend will process the data, train the models, and return the Pipeline Intelligence Report along with the SHAP Explainability Dashboard.

Use the sidebar navigation to explore the Architecture and Model Explainability theory pages.

📂 Directory Structure
Plaintext
finsight-analytics/
├── backend/
│   ├── app.py                 # Flask server and API routing
│   └── analysis.py            # Core ML pipeline, SMOTE, and SHAP graphics engine
├── frontend/
│   ├── index.html             # SPA Entry Point
│   ├── css/
│   │   └── style.css          # Custom animations and overrides
│   ├── js/
│   │   └── main.js            # Global event listeners, API fetch, and DOM routing
│   ├── components/
│   │   ├── navbar.html        # Injectable sidebar UI
│   │   └── buttons.html       # Injectable navigation buttons
│   └── pages/
│       ├── upload.html        # Dashboard view
│       ├── overview.html      # Project theory view
│       ├── architecture.html  # System architecture view
│       ├── modeling.html      # Algorithms & SMOTE view
│       └── explainability.html# SHAP theory view
└── README.md
⚠️ Known Issues / Troubleshooting
Images not rendering: Ensure your Python backend terminal is running and did not crash. Matplotlib uses a headless Agg backend to generate images safely; if a dependency is missing, the frontend will elegantly display the exact Python error.

CORS Errors: Ensure the frontend is being served via a local web server (like VS Code Live Server) and not just opened as a raw file:// in the browser.

👨‍💻 Author
Snehal Ghosh B.Tech Computer Science and Business System

LinkedIn: Snehal Ghosh