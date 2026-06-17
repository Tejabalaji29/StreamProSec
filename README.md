# Security Header Scanner

Production-style internal security assessment tool with a Node.js API backend and a Streamlit dashboard frontend.

## Architecture

```text
User enters URL in Streamlit
        |
        v
Streamlit calls Node.js POST /scan
        |
        v
Node.js scans website headers with Axios
        |
        v
JSON response returned
        |
        v
Streamlit displays metrics, charts, table, and reports
```

## Project Structure

```text
security-scanner/
├── backend/
│   ├── server.js
│   ├── scanner/
│   │   └── headerScanner.js
│   ├── routes/
│   │   └── scanRoutes.js
│   ├── utils/
│   │   └── validation.js
│   └── package.json
├── frontend/
│   ├── app.py
│   └── requirements.txt
├── reports/
├── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

## Backend API

### `POST /scan`

Request:

```json
{
  "url": "https://example.com"
}
```

Response:

```json
{
  "target": "https://example.com/",
  "statusCode": 200,
  "httpsEnabled": true,
  "redirected": false,
  "finalUrl": "https://example.com/",
  "securityScore": 83,
  "riskLevel": "LOW",
  "headers": {
    "Content-Security-Policy": true,
    "Strict-Transport-Security": true,
    "X-Frame-Options": true,
    "X-Content-Type-Options": true,
    "Referrer-Policy": false,
    "Permissions-Policy": true
  },
  "recommendations": [
    "Add Referrer-Policy header."
  ],
  "scanTime": "2026-06-16T11:30:00.000Z"
}
```

### Security Checks

The scanner checks:

- `Content-Security-Policy`
- `Strict-Transport-Security`
- `X-Frame-Options`
- `X-Content-Type-Options`
- `Referrer-Policy`
- `Permissions-Policy`
- HTTPS enabled
- Redirect detection
- Final destination URL
- HTTP status code

### Scoring

| Score | Rating |
| --- | --- |
| 90-100 | Excellent |
| 75-89 | Low Risk |
| 50-74 | Medium Risk |
| 25-49 | High Risk |
| 0-24 | Critical Risk |

The implementation weights HTTPS and each security header for a total score out of 100.

## Local Setup

### 1. Start the Node.js API

```bash
cd backend
npm install
npm start
```

The API runs on `http://localhost:5000`.

Health check:

```bash
curl http://localhost:5000/health
```

Scan example:

```bash
curl -X POST http://localhost:5000/scan \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.com\"}"
```

### 2. Start the Streamlit Dashboard

Open a second terminal:

```bash
cd frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set API_BASE_URL=http://localhost:5000
streamlit run app.py
```

On macOS or Linux, use:

```bash
export API_BASE_URL=http://localhost:5000
streamlit run app.py
```

The dashboard runs on `http://localhost:8501`.

## Docker

Run both services:

```bash
docker compose up --build
```

Services:

- Backend API: `http://localhost:5000`
- Streamlit frontend: `http://localhost:8501`

The Dockerfile uses two targets:

- `backend`
- `frontend`

## Render Deployment: Node.js API

1. Push this project to GitHub.
2. In Render, create a new **Web Service**.
3. Connect the repository.
4. Set the root directory to `backend`.
5. Set runtime to **Node**.
6. Build command:

```bash
npm install
```

7. Start command:

```bash
npm start
```

8. Add environment variables:

```text
NODE_ENV=production
CORS_ORIGIN=*
SCAN_TIMEOUT_MS=10000
```

9. Deploy and note the public Render URL, for example:

```text
https://security-scanner-api.onrender.com
```

## Streamlit Cloud Deployment

1. Push this project to GitHub.
2. In Streamlit Cloud, create a new app.
3. Set the app path to:

```text
frontend/app.py
```

4. Add this secret or environment variable:

```text
API_BASE_URL="https://your-render-api-url.onrender.com"
```

5. Deploy the app.

If your Streamlit Cloud plan uses `secrets.toml`, add:

```toml
API_BASE_URL = "https://your-render-api-url.onrender.com"
```

Then update `frontend/app.py` if you prefer reading from `st.secrets`; the current version reads standard environment variables.

## AWS EC2 Deployment

### Option A: Docker Compose

1. Launch an Ubuntu EC2 instance.
2. Open inbound ports:
   - `22` for SSH
   - `5000` for the API, or keep private behind Nginx
   - `8501` for Streamlit, or keep private behind Nginx
   - `80` and `443` if using Nginx and TLS
3. Install Docker:

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-plugin git
sudo systemctl enable --now docker
```

4. Clone and run:

```bash
git clone https://github.com/YOUR_ORG/security-scanner.git
cd security-scanner
sudo docker compose up --build -d
```

5. Confirm:

```bash
curl http://localhost:5000/health
```

### Option B: Process Manager

Backend:

```bash
sudo apt update
sudo apt install -y nodejs npm python3-venv python3-pip git
cd security-scanner/backend
npm install --omit=dev
npm install -g pm2
PORT=5000 NODE_ENV=production pm2 start server.js --name security-scanner-api
pm2 save
```

Frontend:

```bash
cd ../frontend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
API_BASE_URL=http://localhost:5000 streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```

For production, place Nginx in front of both services and use TLS certificates from Let's Encrypt.

## Security Notes

- This tool performs outbound HTTP requests to user-provided targets. In a sensitive internal environment, consider adding an allowlist, private IP range blocking, request rate limiting, authentication, and audit logging.
- Keep the API private if the scanner is intended only for internal assessments.
- Review scanner behavior before using it against third-party systems.

## Report Export

After every successful scan, the dashboard creates:

- JSON report download
- HTML report download

Reports are generated in memory by Streamlit and offered as downloadable artifacts.

## Environment Variables

| Variable | Service | Default | Purpose |
| --- | --- | --- | --- |
| `PORT` | Backend | `5000` | Express server port |
| `NODE_ENV` | Backend | `development` | Runtime mode |
| `CORS_ORIGIN` | Backend | `*` | Allowed frontend origin |
| `SCAN_TIMEOUT_MS` | Backend | `10000` | Axios scan timeout |
| `API_BASE_URL` | Frontend | `http://localhost:5000` | Backend API URL |

