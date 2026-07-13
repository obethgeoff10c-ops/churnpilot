import os
import io
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, Depends, HTTPException, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Core service imports
from services.auth_service import authenticate_user
from services.model_service import load_active_champion
from services.segmentation_service import classify_customer
from services.retention_service import generate_retention_recommendations
from services.db_service import log_prediction, add_audit_log

app = FastAPI(
    title="ChurnSense AI — REST API Integration Service",
    description="Corporate REST API to automate customer churn prediction, explanation modeling, and next-best-action offer mapping.",
    version="1.0.0"
)

# CORS Setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate Limiting Mockup Middleware
import time
from fastapi import Request
from fastapi.responses import JSONResponse

RATE_LIMIT_DURATION = 60
RATE_LIMIT_REQUESTS = 100
client_requests = {}

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    current_time = time.time()
    
    if client_ip not in client_requests:
        client_requests[client_ip] = []
        
    # Clean up old requests
    client_requests[client_ip] = [req_time for req_time in client_requests[client_ip] if current_time - req_time < RATE_LIMIT_DURATION]
    
    if len(client_requests[client_ip]) >= RATE_LIMIT_REQUESTS:
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Try again later."})
        
    client_requests[client_ip].append(current_time)
    response = await call_next(request)
    return response

# API Auth Simulation
MOCK_API_TOKENS = {
    "churnsense_session_token_admin": "Admin",
    "churnsense_session_token_manager": "Manager",
    "churnsense_session_token_analyst": "Analyst"
}

def verify_token(authorization: Optional[str] = Header(None)) -> str:
    """Verifies Bearer Token in API request header."""
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization Header")
        
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        raise HTTPException(status_code=401, detail="Invalid token scheme. Use Bearer <token>")
        
    token = parts[1]
    if token in MOCK_API_TOKENS:
        return MOCK_API_TOKENS[token]
        
    raise HTTPException(status_code=401, detail="Invalid or expired access token")

# Models for Request Validation
class LoginRequest(BaseModel):
    username: str
    password: str

class CustomerInput(BaseModel):
    genero: str = Field(default="Feminino", description="Gênero: Masculino, Feminino")
    idoso: int = Field(default=0, description="Idoso: 1 (Sim) or 0 (Não)")
    parceiro: str = Field(default="Sim", description="Parceiro: Sim, Não")
    dependentes: str = Field(default="Não", description="Dependentes: Sim, Não")
    tempoDeServico: float = Field(default=12.0, description="Tenure in months")
    ServicoTelefone: str = Field(default="Sim", description="Serviço Telefone: Sim, Não")
    MultiLinhas: str = Field(default="Não", description="MultiLinhas: Sim, Não")
    ServicoInternet: str = Field(default="Fibra óptica", description="Internet: DSL, Fibra óptica, Não")
    ServicoSegurancaCyber: str = Field(default="Não", description="Segurança Cyber: Sim, Não")
    ServicoBackup: str = Field(default="Não", description="Backup: Sim, Não")
    SeguroDispositivos: str = Field(default="Não", description="Seguro Dispositivos: Sim, Não")
    ServicoSuporteTecnico: str = Field(default="Não", description="Suporte Técnico: Sim, Não")
    StreamingTV: str = Field(default="Não", description="Streaming TV: Sim, Não")
    StreamingFilmes: str = Field(default="Não", description="Streaming Filmes: Sim, Não")
    Contrato: str = Field(default="Mensal", description="Contrato: Mensal, 1 Ano, 2 Anos")
    BillingDigital: str = Field(default="Sim", description="Billing Digital: Sim, Não")
    MetodoPagamento: str = Field(default="Cheque Eletrônico", description="Método Pagamento")
    FaturaMensal: float = Field(default=75.0, description="Monthly Charges")
    FaturaTotal: Optional[float] = Field(default=None, description="Total Charges (Calculated if empty)")
    NumTickets: float = Field(default=0.0, description="Customer Service Tickets count")
    NumTicketsTecnico: float = Field(default=0.0, description="Tech Issues Tickets count")

@app.get("/api/v1/health")
def health_check():
    """Health check endpoint returning model configuration."""
    model_name = "None"
    champion = load_active_champion()
    if champion:
        model_name = champion['model_name']
        
    return {
        "status": "online",
        "timestamp": pd.Timestamp.now().isoformat(),
        "version": "1.0.0",
        "active_model": model_name
    }

@app.post("/api/v1/auth/login")
def login(req: LoginRequest):
    """Logs in and issues Bearer access tokens."""
    user = authenticate_user(req.username, req.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
        
    # Generate token matching role
    token = f"churnsense_session_token_{user['role'].lower()}"
    return {
        "status": "success",
        "token": token,
        "role": user['role']
    }

@app.post("/api/v1/predict/single")
def predict_single(customer: CustomerInput, role: str = Depends(verify_token)):
    """Predicts churn risk for a single customer json payload."""
    champion = load_active_champion()
    if not champion:
        raise HTTPException(status_code=503, detail="Active machine learning model not found on server")
        
    model = champion['model']
    preprocessor = champion['preprocessor']
    
    # Adapt Pydantic object to dict
    cust_dict = customer.dict()
    if cust_dict['FaturaTotal'] is None:
        cust_dict['FaturaTotal'] = cust_dict['FaturaMensal'] * cust_dict['tempoDeServico']
        
    # Run prediction
    try:
        X_encoded = preprocessor.transform_dict(cust_dict)
        prob = float(model.predict_proba(X_encoded)[0][1])
        pred = int(model.predict(X_encoded)[0])
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preprocessing or inference execution error: {str(e)}")
        
    # segment & actions
    segment, tags = classify_customer(cust_dict, prob)
    rec = generate_retention_recommendations(cust_dict, prob)
    risk_tier = rec['priority'] + " Risk"
    health_score = max(0.0, min(100.0, (1 - prob) * 100 - cust_dict['NumTickets'] * 10))
    
    # Save log
    customer_id = f"CS-API-{np.random.randint(10000, 99999)}"
    log_prediction(
        customer_id=customer_id,
        churn_prob=prob,
        churn_predicted=pred,
        risk_tier=risk_tier,
        reason="API prediction trigger",
        action=rec['actions'][0]['action'],
        confidence=0.85 if (prob > 0.8 or prob < 0.2) else 0.65,
        revenue=cust_dict['FaturaMensal']
    )
    add_audit_log("api_service", "API Predict Single", f"ID: {customer_id} | Risk: {prob:.1%}")
    
    return {
        "customer_id": customer_id,
        "churn_probability": round(prob, 4),
        "churn_predicted": pred,
        "risk_tier": risk_tier,
        "health_score": round(health_score, 1),
        "segment": segment,
        "recommended_action": rec['actions'][0]['action'],
        "recommended_offer": rec['actions'][0]['detail']
    }

@app.post("/api/v1/predict/batch")
def predict_batch(file: UploadFile = File(...), role: str = Depends(verify_token)):
    """Processes batch inference file uploads (CSV)."""
    champion = load_active_champion()
    if not champion:
        raise HTTPException(status_code=503, detail="Active machine learning model not found on server")
        
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV uploads supported on this endpoint")
        
    model = champion['model']
    preprocessor = champion['preprocessor']
    
    try:
        contents = file.file.read()
        df_input = pd.read_csv(io.StringIO(contents.decode('utf-8')))
        
        # Verify columns
        required = ['tempoDeServico', 'FaturaMensal', 'FaturaTotal']
        for col in required:
            if col not in df_input.columns:
                raise HTTPException(status_code=400, detail=f"Input file missing column: {col}")
                
        # Inference
        X_encoded = preprocessor.transform(df_input)
        probs = model.predict_proba(X_encoded)[:, 1]
        preds = model.predict(X_encoded)
        
        results = []
        for idx, row in df_input.iterrows():
            prob = float(probs[idx])
            pred = int(preds[idx])
            
            cust_dict = dict(row)
            segment, _ = classify_customer(cust_dict, prob)
            rec = generate_retention_recommendations(cust_dict, prob)
            risk_tier = rec['priority'] + " Risk"
            
            results.append({
                "row_index": idx,
                "customer_id": row.get('customer_id', f"CS-API-BATCH-{idx}"),
                "churn_probability": round(prob, 4),
                "churn_predicted": pred,
                "risk_tier": risk_tier,
                "segment": segment,
                "recommended_action": rec['actions'][0]['action']
            })
            
        add_audit_log("api_service", "API Batch Prediction", f"Records: {len(df_input)}")
        return {
            "status": "success",
            "total_records": len(df_input),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Batch execution error: {str(e)}")
