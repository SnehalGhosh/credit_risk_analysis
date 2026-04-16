import pandas as pd
import numpy as np
import traceback
import io
import base64

# --- CRITICAL GRAPHICS FIX ---
# Load pyplot first and force the backend switch to prevent the attribute error.
import matplotlib.pyplot as plt
plt.switch_backend('Agg') 
import seaborn as sns
# -----------------------------

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import roc_auc_score, accuracy_score, recall_score, roc_curve, confusion_matrix
from imblearn.over_sampling import SMOTE
import shap

def process_credit_data(filepath):
    try:
        # 1. LOAD DATA & INITIAL CLEANING
        df = pd.read_csv(filepath, on_bad_lines='skip')
        if len(df) > 10000:
            df = df.sample(n=10000, random_state=42)
            
        df.columns = [str(c).strip().lower() for c in df.columns]
        df = df.replace(r'^\s*$', np.nan, regex=True)

        # 2. DETECT & EXTRACT TARGET
        target_col = None
        for cand in ['churn', 'default', 'status', 'loan_status', 'target', 'class', 'label', 'y', 'default.payment.next.month']:
            if cand in df.columns:
                target_col = cand
                break
        
        if not target_col:
            target_col = [c for c in df.columns if df[c].nunique() == 2][-1]

        y_str = df[target_col].astype(str)
        minority_val = y_str.value_counts().idxmin()
        y = (y_str == minority_val).astype(int)
        
        X = df.drop(target_col, axis=1)

        # 3. DROP USELESS COLUMNS
        cols_to_drop = [c for c in X.columns if any(sub in c for sub in ['id', 'name', 'zip', 'date', 'phone', 'email']) or X[c].isnull().mean() > 0.5]
        X = X.drop(columns=cols_to_drop)

        # 4. SLEDGEHAMMER TEXT-TO-NUMBER
        for col in X.columns:
            X[col] = pd.to_numeric(X[col], errors='ignore')

        num_cols = X.select_dtypes(include=np.number).columns
        cat_cols = X.select_dtypes(exclude=np.number).columns

        if len(num_cols) > 0:
            X[num_cols] = X[num_cols].fillna(X[num_cols].median())
        if len(cat_cols) > 0:
            for c in cat_cols:
                X[c] = X[c].fillna(X[c].mode()[0] if not X[c].mode().empty else 'Unknown')
                X[c] = X[c].astype(str)

        X = pd.get_dummies(X, columns=cat_cols, drop_first=True)
        X = X.astype(float)

        # 5. ML PIPELINE
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        try:
            smote = SMOTE(random_state=42)
            X_train_res, y_train_res = smote.fit_resample(X_train_scaled, y_train)
        except Exception:
            X_train_res, y_train_res = X_train_scaled, y_train

        models = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=50, max_depth=10, random_state=42),
            'XGBoost': XGBClassifier(n_estimators=50, max_depth=6, eval_metric='logloss', random_state=42)
        }

        model_results = []
        best_auc = 0
        best_model_name = ""
        best_model = None

        for name, model in models.items():
            model.fit(X_train_res, y_train_res)
            y_pred = model.predict(X_test_scaled)
            y_proba = model.predict_proba(X_test_scaled)[:, 1] if hasattr(model, "predict_proba") else y_pred
            
            auc = roc_auc_score(y_test, y_proba)
            model_results.append({
                "model": name, 
                "accuracy": round(accuracy_score(y_test, y_pred), 4), 
                "recall": round(recall_score(y_test, y_pred), 4), 
                "auc": round(auc, 4)
            })
            if auc > best_auc: 
                best_auc = auc
                best_model_name = name
                best_model = model

        # ==========================================
        # 6. GRAPHICS & EXPLAINABILITY (The getvalue() Fix)
        # ==========================================
        graphs = {}

        # Plot 1: ROC Curve
        try:
            plt.clf()
            plt.figure(figsize=(6, 4))
            y_best_proba = best_model.predict_proba(X_test_scaled)[:, 1]
            fpr, tpr, _ = roc_curve(y_test, y_best_proba)
            plt.plot(fpr, tpr, color='blue', lw=2, label=f'AUC = {best_auc:.2f}')
            plt.plot([0, 1], [0, 1], color='gray', lw=1, linestyle='--')
            plt.title(f'ROC Curve ({best_model_name})')
            plt.xlabel('False Positive Rate')
            plt.ylabel('True Positive Rate')
            plt.legend(loc="lower right")
            
            buf_roc = io.BytesIO()
            plt.savefig(buf_roc, format='png', bbox_inches='tight', dpi=100)
            graphs['roc'] = base64.b64encode(buf_roc.getvalue()).decode('ascii')
            plt.close('all')
            buf_roc.close()
        except Exception as e:
            graphs['roc'] = f"ERR: {str(e)}"

        # Plot 2: Confusion Matrix
        try:
            plt.clf()
            plt.figure(figsize=(5, 4))
            y_best_pred = best_model.predict(X_test_scaled)
            sns.heatmap(confusion_matrix(y_test, y_best_pred), annot=True, fmt='d', cmap='Blues', cbar=False)
            plt.title('Confusion Matrix')
            plt.ylabel('Actual Risk')
            plt.xlabel('Predicted Risk')
            
            buf_conf = io.BytesIO()
            plt.savefig(buf_conf, format='png', bbox_inches='tight', dpi=100)
            graphs['confusion'] = base64.b64encode(buf_conf.getvalue()).decode('ascii')
            plt.close('all')
            buf_conf.close()
        except Exception as e:
            graphs['confusion'] = f"ERR: {str(e)}"

        # Plot 3: SHAP Feature Importance
        try:
            plt.clf()
            plt.figure(figsize=(7, 5)) 
            xgb_model = models['XGBoost']
            explainer = shap.TreeExplainer(xgb_model)
            X_shap = pd.DataFrame(X_test_scaled[:300], columns=X.columns)
            shap_values = explainer.shap_values(X_shap)
            
            shap.summary_plot(shap_values, X_shap, show=False, plot_type="bar")
            plt.title("SHAP Feature Importance (Top Risk Drivers)")
            
            buf_shap = io.BytesIO()
            plt.savefig(buf_shap, format='png', bbox_inches='tight', dpi=100)
            graphs['shap'] = base64.b64encode(buf_shap.getvalue()).decode('ascii')
            plt.close('all')
            buf_shap.close()
        except Exception as e:
            graphs['shap'] = f"ERR: {str(e)}"

        # 7. RETURN STRUCTURED RESULTS
        return {
            "target_identified": target_col,
            "original_rows": len(y),
            "features_used": X.shape[1],
            "model_comparison": model_results,
            "best_model": best_model_name,
            "graphs": graphs
        }

    except Exception as e:
        traceback.print_exc()
        raise ValueError(f"Analysis Pipeline Error: {str(e)}")