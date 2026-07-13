<div align="center">
  <h1>🚀 ChurnSense AI</h1>
  <p><b>Predict • Explain • Retain</b></p>
  <p><i>An Enterprise SaaS Platform for Intelligent Customer Retention</i></p>
</div>

---

## 📖 Overview

**ChurnSense AI** is a production-grade machine learning platform designed to help subscription-based businesses (SaaS, Telecom, Media) proactively identify at-risk customers, understand the drivers behind their dissatisfaction, and automatically generate personalized retention strategies.

Moving beyond simple notebooks, ChurnSense AI is built as a complete commercial software product featuring a decoupled microservices architecture, a premium executive dashboard, and a secure REST API.

---

## ✨ Core Features

* 🧠 **Advanced ML Inference**: Ensemble modeling (XGBoost, Random Forest, LightGBM) to accurately predict churn probability.
* 📊 **Executive Dashboard**: Real-time tracking of critical SaaS metrics including MRR, ARR, LTV, CAC, and Churn Rate.
* 🤖 **AI Copilot**: An intelligent business advisor that processes natural language queries to deliver data-backed insights without hallucination.
* 🎯 **Smart Retention Engine**: Automatically segments users (Enterprise, VIP, Standard) and generates tailored promotional campaigns (e.g., Executive 1-on-1s, Annual Contract Discounts).
* 🔌 **REST API Integration**: Secure FastAPI endpoints for seamless integration with CRMs like Salesforce and HubSpot.
* 🔒 **Enterprise Security**: Role-based access control (Admin, Manager, Analyst), robust input validation, and API rate limiting.

---

## 🏗 Architecture

ChurnSense AI utilizes a decoupled, service-oriented architecture ensuring scalability and maintainability:

1. **Presentation Layer (Frontend)**
   - Built with **Streamlit** leveraging custom CSS for a premium, glassmorphism-inspired UI.
   - Supports dynamic Light/Dark mode and responsive layouts.
   
2. **Business Logic Layer (Services)**
   - Modularized Python services (`analytics_service`, `recommendation_service`, `ai_service`) handling core domain logic.
   
3. **Inference & Data Layer (Backend)**
   - **FastAPI** providing high-performance REST endpoints.
   - Relational **SQLite** database tracking historical predictions, customer profiles, audit logs, and billing history.
   - Serialized ML models with rigorous version control (`model_version.json`).

---

## 🛠 Tech Stack

- **Machine Learning**: Scikit-Learn, XGBoost, Pandas, Numpy
- **Backend API**: FastAPI, Uvicorn, Pydantic
- **Frontend / UI**: Streamlit, Plotly (Interactive Charts), Vanilla CSS
- **Database**: SQLite3 (Schema-driven relational data)
- **DevOps**: Docker, Docker Compose, GitHub Actions

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Docker & Docker Compose (Optional for containerized deployment)

### Local Development Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/ChurnSense-AI.git
   cd ChurnSense-AI
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**:
   - To launch the interactive frontend dashboard:
     ```bash
     streamlit run app.py
     ```
   - To launch the REST API server:
     ```bash
     uvicorn api.main:app --reload
     ```

### Containerized Deployment
Deploy both the frontend and backend simultaneously using Docker Compose:
```bash
docker-compose up --build
```

---

## 📚 Documentation

Detailed documentation is available in the `docs/` directory:
- [Deployment Guide](docs/DEPLOYMENT.md) - Cloud orchestration and scaling strategies.
- [API Reference](docs/API_REFERENCE.md) - Endpoint specifications, authentication, and payload schemas.

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
