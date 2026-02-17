# Python Time Tracking Web App

A full-stack time tracking application using a Python-only stack (FastAPI + Streamlit), designed to run in Kubernetes.

## Architecture

- **Backend**: FastAPI, SQLite (File-based), SQLAlchemy, Pydantic.
- **Frontend**: Streamlit.
- **Database**: SQLite (Persisted via PVC in K8s).
- **Auth**: Google SSO (Token verification).

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- [kind](https://kind.sigs.k8s.io/) (Kubernetes in Docker)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)

## Getting Started

### 1. Create a local Kubernetes cluster
```bash
kind create cluster --name time-tracker
```

### 2. Build Docker Images
Since we are using `kind`, we need to build images and load them into the control plane, or push to a registry. Loading them is easier for local dev.

```bash
# Build Backend
docker build -t time-tracker-backend:latest ./backend

# Build Frontend
docker build -t time-tracker-frontend:latest ./frontend
```

### 3. Load Images into Kind
```bash
kind load docker-image time-tracker-backend:latest --name time-tracker
kind load docker-image time-tracker-frontend:latest --name time-tracker
```

### 4. Deploy to Kubernetes
```bash
# Apply PVC
kubectl apply -f k8s/pvc.yaml

# Apply Backend
kubectl apply -f k8s/backend.yaml

# Apply Frontend
kubectl apply -f k8s/frontend.yaml
```

### 5. Access the Application

Wait for pods to be ready:
```bash
kubectl get pods -w
```

Forward the frontend port to localhost:
```bash
kubectl port-forward service/frontend 8501:8501
```

Forward the backend port (REQUIRED for Google SSO Callback):
```bash
kubectl port-forward service/backend 8080:8000
```

Now open [http://localhost:8501](http://localhost:8501) in your browser.

## Configuration

- **Google SSO**: Update `k8s/backend.yaml` with your `GOOGLE_CLIENT_ID`.
- **Database**: The SQLite database is stored in the `sqlite-pvc` volume.

## Features

- **Login**: Use Google ID Token (or fake it if you disable verification in code for dev).
- **Admin**: The first user to login is automatically made Admin.
- **Projects**: Admins can create projects.
- **Time Tracking**: Users can log time, adhering to daily limits.
- **Reports**: Admins can export Excel reports.
For Google SSO to work with the redirect URI http://localhost:8080/callback, you MUST port-forward the backend service:
kubectl port-forward service/backend 8080:8000
