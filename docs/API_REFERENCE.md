# ChurnSense AI — API Reference

ChurnSense AI exposes a robust REST API powered by FastAPI, enabling seamless integration with external CRM platforms (e.g., Salesforce, HubSpot), billing systems, and BI tools.

## Base URL
`http://localhost:8000/api/v1`

---

## Authentication
All endpoints (except `/health`) require a valid JWT Bearer Token.

**Header Format**:
```http
Authorization: Bearer <token>
```

---

## Endpoints

### 1. System Health
Verify that the ML inference engine and API are online.

**Endpoint**: `GET /health`

**Response (200 OK)**:
```json
{
  "status": "online",
  "timestamp": "2023-10-25T14:30:00Z",
  "version": "1.0.0",
  "active_model": "Random Forest"
}
```

---

### 2. Predict Single Customer Churn
Evaluate a single customer profile in real-time, receiving churn probabilities and tailored retention actions.

**Endpoint**: `POST /predict/single`

**Request Body**:
```json
{
  "genero": "Feminino",
  "idoso": 0,
  "parceiro": "Sim",
  "dependentes": "Não",
  "tempoDeServico": 24.0,
  "ServicoTelefone": "Sim",
  "MultiLinhas": "Não",
  "ServicoInternet": "Fibra óptica",
  "ServicoSegurancaCyber": "Não",
  "ServicoBackup": "Sim",
  "SeguroDispositivos": "Não",
  "ServicoSuporteTecnico": "Não",
  "StreamingTV": "Sim",
  "StreamingFilmes": "Não",
  "Contrato": "Mensal",
  "BillingDigital": "Sim",
  "MetodoPagamento": "Cheque Eletrônico",
  "FaturaMensal": 89.90,
  "FaturaTotal": 2157.60
}
```

**Response (200 OK)**:
```json
{
  "customer_id": "CS-API-48291",
  "churn_probability": 0.7241,
  "churn_predicted": 1,
  "risk_tier": "High Risk",
  "health_score": 27.6,
  "segment": "Standard",
  "recommended_action": "20% Annual Contract Discount",
  "recommended_offer": "Offer a 20% discount if they switch to a 1-Year or 2-Year contract."
}
```

---

### 3. Batch Predict Churn
Process large datasets via CSV upload for nightly batch jobs or CRM syncs.

**Endpoint**: `POST /predict/batch`

**Form-Data**:
- `file`: CSV file containing customer data.

**Response (200 OK)**:
```json
{
  "status": "success",
  "total_records": 1500,
  "results": [
    {
        "row_index": 0,
        "customer_id": "CUST-1001",
        "churn_probability": 0.1245,
        "churn_predicted": 0,
        "risk_tier": "Low Risk",
        "segment": "VIP",
        "recommended_action": "Referral Bonus Campaign"
    }
  ]
}
```

---

## Error Handling

The API uses standard HTTP status codes:
- **400 Bad Request**: Invalid input payload or missing CSV columns.
- **401 Unauthorized**: Missing or invalid Bearer token.
- **429 Too Many Requests**: Rate limit exceeded (Default: 100 req / min).
- **500 Internal Server Error**: Processing or database failure.
- **503 Service Unavailable**: No active machine learning model deployed.
