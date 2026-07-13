# Deploying ChurnSense AI

ChurnSense AI is designed for seamless deployment across modern cloud infrastructure using Docker, enabling independent scaling of the frontend presentation layer and the backend inference engine.

---

## 1. Local Deployment (Docker Compose)

The easiest way to run the entire stack locally for development or testing.

1. Ensure Docker Desktop is installed and running.
2. Clone the repository.
3. Build and launch the containers:
   ```bash
   docker-compose up --build -d
   ```
4. Access the platforms:
   - **Frontend UI (Streamlit)**: `http://localhost:8501`
   - **Backend API (FastAPI)**: `http://localhost:8000/docs` (Swagger UI)

To view logs:
```bash
docker-compose logs -f
```

---

## 2. Cloud Deployment (AWS / Azure / GCP)

For production, we recommend deploying the containers to a managed orchestration service like **AWS ECS (Fargate)** or **Google Cloud Run**.

### Pushing to a Container Registry
```bash
# Build images
docker build -t churnsense-frontend -f Dockerfile .
docker build -t churnsense-backend -f Dockerfile .

# Tag and push (Example: AWS ECR)
docker tag churnsense-frontend:latest 123456789012.dkr.ecr.us-east-1.amazonaws.com/churnsense-frontend:latest
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/churnsense-frontend:latest
```

### Environment Configuration
Ensure your cloud environment variables match `.env.example`:
- `API_URL` (in frontend) must point to the public load balancer URL of your backend.
- `SECRET_KEY` must be a strong, randomly generated string.

---

## 3. Platform-as-a-Service (Render / Railway)

If you prefer a managed PaaS without managing Docker explicitly:

1. **Backend (FastAPI)**:
   - Connect your GitHub repo to Render.
   - Create a new "Web Service".
   - Start Command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

2. **Frontend (Streamlit)**:
   - Create a second "Web Service".
   - Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
   - Set Environment Variable `API_URL` to point to the Render URL of your backend service.
