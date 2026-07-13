import os
import pickle
import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional, List
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, recall_score
import sqlite3
from datetime import datetime

# Handle optional XGBoost import (may fail due to libomp on Mac)
XGBOOST_AVAILABLE = False
try:
    import xgboost as xgb
    # Check if we can actually instantiate/use it to verify shared library load
    test_xgb = xgb.XGBClassifier()
    XGBOOST_AVAILABLE = True
except (ImportError, Exception):
    xgb = None

# Handle optional LightGBM import
LIGHTGBM_AVAILABLE = False
try:
    import lightgbm as lgb
    test_lgb = lgb.LGBMClassifier()
    LIGHTGBM_AVAILABLE = True
except (ImportError, Exception):
    lgb = None

# Handle optional CatBoost import
CATBOOST_AVAILABLE = False
try:
    from catboost import CatBoostClassifier
    CATBOOST_AVAILABLE = True
except (ImportError, Exception):
    CatBoostClassifier = None

# Paths config
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
DATA_PATH = os.path.join(BASE_DIR, 'train_churn.csv')
os.makedirs(MODELS_DIR, exist_ok=True)

CATEGORICAL_COLS = [
    'genero', 'parceiro', 'dependentes', 'ServicoTelefone', 'MultiLinhas',
    'ServicoInternet', 'ServicoSegurancaCyber', 'ServicoBackup', 'SeguroDispositivos',
    'ServicoSuporteTecnico', 'StreamingTV', 'StreamingFilmes', 'Contrato',
    'BillingDigital', 'MetodoPagamento'
]

NUMERICAL_COLS = ['tempoDeServico', 'FaturaMensal', 'FaturaTotal']

class ChurnPreprocessor:
    """Encapsulates cleaning, imputation, scaling, and categorical encoding."""
    def __init__(self):
        self.scaler = MinMaxScaler()
        self.encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
        self.imputation_values: Dict[str, float] = {}
        self.feature_names: List[str] = []

    def fit(self, df: pd.DataFrame) -> 'ChurnPreprocessor':
        # 1. Calculate numeric imputations dynamically
        df_copy = df.copy()
        df_copy['FaturaTotal'] = pd.to_numeric(df_copy['FaturaTotal'], errors='coerce')
        
        self.imputation_values['tempoDeServico'] = float(df_copy['tempoDeServico'].abs().median())
        self.imputation_values['FaturaMensal'] = float(df_copy['FaturaMensal'].abs().median())
        self.imputation_values['FaturaTotal'] = float(df_copy['FaturaTotal'].abs().median())
        
        # Clean categories & fit encoder
        df_clean = self._clean_df(df_copy)
        self.encoder.fit(df_clean[CATEGORICAL_COLS])
        
        # Fit scaler
        scaled_features = df_clean[NUMERICAL_COLS].copy()
        self.scaler.fit(scaled_features)
        
        # Store feature names for transparency/explainability
        cat_features = list(self.encoder.get_feature_names_out(CATEGORICAL_COLS))
        self.feature_names = NUMERICAL_COLS + cat_features + ['NumTickets', 'NumTicketsTecnico']
        return self

    def _clean_df(self, df: pd.DataFrame) -> pd.DataFrame:
        df_clean = df.copy()
        
        # Convert numeric and absolute value corrections
        df_clean['FaturaTotal'] = pd.to_numeric(df_clean['FaturaTotal'], errors='coerce')
        df_clean['tempoDeServico'] = df_clean['tempoDeServico'].abs().fillna(self.imputation_values.get('tempoDeServico', 35))
        df_clean['FaturaMensal'] = df_clean['FaturaMensal'].abs().fillna(self.imputation_values.get('FaturaMensal', 66))
        df_clean['FaturaTotal'] = df_clean['FaturaTotal'].abs().fillna(self.imputation_values.get('FaturaTotal', 2275))
        
        # Ticket fields
        df_clean['NumTickets'] = df_clean['NumTickets'].fillna(0)
        df_clean['NumTicketsTecnico'] = df_clean['NumTicketsTecnico'].fillna(0)
        
        # Categorical replacements & fills
        df_clean['genero'] = df_clean['genero'].fillna('Masculino')
        df_clean['idoso'] = df_clean['idoso'].fillna(0).astype(int)
        df_clean['parceiro'] = df_clean['parceiro'].fillna('Não')
        df_clean['dependentes'] = df_clean['dependentes'].fillna('Não')
        df_clean['ServicoTelefone'] = df_clean['ServicoTelefone'].fillna('Sim')
        df_clean['MultiLinhas'] = df_clean['MultiLinhas'].fillna('Não')
        
        for col in ['ServicoInternet', 'ServicoSegurancaCyber', 'ServicoBackup', 'SeguroDispositivos', 'ServicoSuporteTecnico', 'StreamingTV', 'StreamingFilmes']:
            df_clean[col] = df_clean[col].fillna('Não')
            df_clean[col] = df_clean[col].replace('Sem serviço de internet', 'Não')
            df_clean[col] = df_clean[col].replace('Sem serviço de telefone', 'Não')
            
        df_clean['Contrato'] = df_clean['Contrato'].fillna('Mensal')
        df_clean['BillingDigital'] = df_clean['BillingDigital'].fillna('Sim')
        df_clean['MetodoPagamento'] = df_clean['MetodoPagamento'].fillna('Cheque Eletrônico')
        
        return df_clean

    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """Cleans, encodes and scales data using fitted parameters."""
        df_clean = self._clean_df(df)
        
        # Encode categoricals
        encoded_cats = self.encoder.transform(df_clean[CATEGORICAL_COLS])
        
        # Scale numericals
        scaled_nums = self.scaler.transform(df_clean[NUMERICAL_COLS])
        
        # Custom columns (NumTickets, NumTicketsTecnico) are numeric but not scaled directly as they are count thresholds
        other_nums = df_clean[['NumTickets', 'NumTicketsTecnico']].values
        
        # Concatenate features: NUMERICAL_COLS (scaled), CATEGORICAL_COLS (encoded), support features
        return np.hstack([scaled_nums, encoded_cats, other_nums])

    def transform_dict(self, data_dict: Dict[str, Any]) -> np.ndarray:
        """Transforms a single customer input dictionary for inference."""
        df = pd.DataFrame([data_dict])
        return self.transform(df)


def get_db_conn() -> sqlite3.Connection:
    db_path = os.path.join(BASE_DIR, 'data', 'churnsense.db')
    conn = sqlite3.connect(db_path)
    return conn

def register_model_in_db(version: str, model_type: str, accuracy: float, f1: float, auc: float, filepath: str) -> None:
    """Registers a model version in the SQLite database and sets it active."""
    conn = get_db_conn()
    cursor = conn.cursor()
    try:
        # Set all other versions to inactive
        cursor.execute("UPDATE model_versions SET active = 0")
        cursor.execute("""
            INSERT OR REPLACE INTO model_versions (version, model_type, accuracy, f1_score, auc_roc, filepath, active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
        """, (version, model_type, accuracy, f1, auc, filepath))
        conn.commit()
    except Exception as e:
        print(f"Error registering model in DB: {e}")
    finally:
        conn.close()

def train_and_select_model(csv_path: str = DATA_PATH) -> Tuple[str, Dict[str, float]]:
    """Trains, compares and saves the champion model to models/ directory."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Training dataset not found at {csv_path}")

    # Load and clean target nulls
    df = pd.read_csv(csv_path, sep=';')
    df = df.dropna(subset=['Churn'])
    
    X_raw = df.drop(columns=['Churn'])
    y = df['Churn'].astype(int).values

    # Preprocess
    preprocessor = ChurnPreprocessor()
    preprocessor.fit(X_raw)
    X = preprocessor.transform(X_raw)

    # Train / Val Split
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Decision Tree': DecisionTreeClassifier(max_depth=6, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
    }

    if XGBOOST_AVAILABLE:
        models['XGBoost'] = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1, eval_metric='logloss', random_state=42)
    if LIGHTGBM_AVAILABLE:
        models['LightGBM'] = lgb.LGBMClassifier(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42, verbose=-1)
    if CATBOOST_AVAILABLE:
        models['CatBoost'] = CatBoostClassifier(iterations=100, depth=5, learning_rate=0.1, verbose=0, random_state=42)

    best_f1 = 0.0
    champion_name = ''
    champion_model = None
    champion_metrics = {}

    results = {}

    for name, clf in models.items():
        try:
            clf.fit(X_train, y_train)
            preds = clf.predict(X_val)
            probs = clf.predict_proba(X_val)[:, 1] if hasattr(clf, 'predict_proba') else preds
            
            acc = accuracy_score(y_val, preds)
            f1 = f1_score(y_val, preds)
            rec = recall_score(y_val, preds)
            auc = roc_auc_score(y_val, probs)
            
            results[name] = {'accuracy': acc, 'f1': f1, 'recall': rec, 'auc': auc}
            
            # Select champion based on highest F1-score
            if f1 > best_f1:
                best_f1 = f1
                champion_name = name
                champion_model = clf
                champion_metrics = {'accuracy': acc, 'f1': f1, 'recall': rec, 'auc': auc}
        except Exception as e:
            print(f"Error training {name}: {e}")

    # Save Preprocessor and Model
    version_id = f"v_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    model_filename = f"model_{version_id}.pkl"
    model_path = os.path.join(MODELS_DIR, model_filename)
    
    payload = {
        'preprocessor': preprocessor,
        'model': champion_model,
        'model_name': champion_name,
        'metrics': champion_metrics,
        'feature_names': preprocessor.feature_names
    }

    with open(model_path, 'wb') as f:
        pickle.dump(payload, f)
        
    # Also save as generic champion pointer
    champion_pointer_path = os.path.join(MODELS_DIR, 'active_champion.pkl')
    with open(champion_pointer_path, 'wb') as f:
        pickle.dump(payload, f)

    # Save Production JSON Metadata (for DevOps / Auditing)
    import json
    metadata = {
        "version_id": version_id,
        "model_name": champion_name,
        "timestamp": datetime.now().isoformat(),
        "metrics": champion_metrics,
        "features_count": len(preprocessor.feature_names),
        "status": "active"
    }
    with open(os.path.join(MODELS_DIR, 'model_version.json'), 'w') as f:
        json.dump(metadata, f, indent=4)

    # Register in DB
    register_model_in_db(
        version=version_id,
        model_type=champion_name,
        accuracy=champion_metrics['accuracy'],
        f1=champion_metrics['f1'],
        auc=champion_metrics['auc'],
        filepath=model_filename
    )

    print(f"Champion Selected: {champion_name} ({version_id}) | F1: {champion_metrics['f1']:.4f}")
    return champion_name, champion_metrics


def load_active_champion() -> Optional[Dict[str, Any]]:
    """Loads the active serialized champion model and preprocessor."""
    path = os.path.join(MODELS_DIR, 'active_champion.pkl')
    if not os.path.exists(path):
        return None
    with open(path, 'rb') as f:
        return pickle.load(f)
