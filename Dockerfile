FROM node:20-alpine AS backend
WORKDIR /app/backend
COPY backend/package*.json ./
RUN npm install --omit=dev
COPY backend ./
EXPOSE 5000
CMD ["node", "server.js"]

FROM python:3.11-slim AS frontend
WORKDIR /app/frontend
COPY frontend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY frontend ./
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]

