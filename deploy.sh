#!/bin/bash
set -e

echo "Checking dependencies..."
for cmd in docker kind kubectl; do
  if ! command -v $cmd &> /dev/null; then
    echo "$cmd is not installed. Please install it first."
    if [ "$cmd" == "docker" ]; then
      echo "  -> Brew: brew install --cask docker (then OPEN Docker Desktop)"
    else
      echo "  -> Brew: brew install $cmd"
    fi
    exit 1
  fi
done

# Check if Docker daemon is running
if ! docker info > /dev/null 2>&1; then
  echo "Docker daemon is not running. Please start Docker Desktop."
  exit 1
fi

# Check if kind cluster exists
if ! kind get clusters | grep -q "^time-tracker$"; then
  echo "Creating Kind cluster 'time-tracker'..."
  kind create cluster --name time-tracker
else
  echo "Kind cluster 'time-tracker' already exists."
fi

echo "Building Backend..."
docker build -t time-tracker-backend:latest ./backend

echo "Building Frontend..."
docker build -t time-tracker-frontend:latest ./frontend

echo "Loading images into Kind..."
kind load docker-image time-tracker-backend:latest --name time-tracker
kind load docker-image time-tracker-frontend:latest --name time-tracker

echo "Deploying to Kubernetes..."
# Create secret from .env file (if it exists)
if [ -f .env ]; then
  kubectl delete secret backend-secrets --ignore-not-found
  kubectl create secret generic backend-secrets --from-env-file=.env
else
  echo "WARNING: .env file not found. Secrets/Env vars might be missing."
fi

kubectl apply -f k8s/pvc.yaml
kubectl apply -f k8s/backend.yaml
kubectl apply -f k8s/frontend.yaml

echo "Waiting for rollout..."
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend

echo "Deployment complete!"
echo "Run 'kubectl port-forward service/frontend 8501:8501' to access the app."
