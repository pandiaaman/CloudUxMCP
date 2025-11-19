# Quick Start Guide

## Installation

1. **Create and activate virtual environment:**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

3. **Configure credentials:**
- Copy `.env.example` to `.env`
- Edit `.env` with your MediaCentral credentials

## Running the Server

### Start the FastAPI server:
```powershell
python main.py
```

Or with uvicorn:
```powershell
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Access the API:
- **API Documentation:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **Root Endpoint:** http://localhost:8000

## Testing

### Test with the provided script:
```powershell
# Edit test_server.py with your credentials first
python test_server.py
```

### Test with curl:
```powershell
# Authenticate
curl -X POST http://localhost:8000/api/authenticate `
  -H "Content-Type: application/json" `
  -d '{\"mcs_host\":\"your-host\",\"username\":\"user\",\"password\":\"pass\",\"bearer_token\":\"token\"}'

# Get service roots
curl http://localhost:8000/api/service-roots

# Get systems
curl http://localhost:8000/api/systems
```

## Common Commands

### Check auth status:
```powershell
curl http://localhost:8000/api/auth-status
```

### Get PAM systems only:
```powershell
curl "http://localhost:8000/api/systems?system_type=interplay-pam"
```

### Get specific resource:
```powershell
curl "http://localhost:8000/api/resources?resource_name=loc:root-item"
```

## Next Steps

1. Authenticate with your credentials
2. Get service roots to see available systems
3. Browse systems and resources
4. Make custom API calls to specific endpoints
5. Extend with new tools and features (see README.md)

For detailed documentation, see **README.md**
