# MediaCentral MCP Server - Getting Started Checklist

Use this checklist to set up and verify your MediaCentral MCP Server installation.

## 📋 Setup Checklist

### Prerequisites
- [ ] Python 3.8 or higher installed
- [ ] PowerShell available (Windows)
- [ ] MediaCentral credentials available:
  - [ ] Host name (e.g., mun-esx6-ux.global.avidww.com)
  - [ ] Username
  - [ ] Password
  - [ ] Bearer token
- [ ] Network access to MediaCentral host

### Installation
- [ ] Clone or download the project to your workspace
- [ ] Open PowerShell in the project directory
- [ ] Run setup script: `.\setup.ps1`
- [ ] Verify virtual environment created (`venv` folder exists)
- [ ] Verify dependencies installed (no errors in setup)
- [ ] Verify `.env` file created from `.env.example`

### Configuration
- [ ] Open `.env` file in text editor
- [ ] Update `MCS_HOST` with your MediaCentral host
- [ ] Update `MCS_USER` with your username
- [ ] Update `MCS_PASSWORD` with your password
- [ ] Update `BEARER_TOKEN` with your bearer token
- [ ] Save `.env` file
- [ ] Ensure `.env` is in `.gitignore` (security)

### First Run
- [ ] Activate virtual environment: `.\venv\Scripts\Activate.ps1`
- [ ] Start server: `python main.py`
- [ ] Verify server starts without errors
- [ ] Verify message shows: "Uvicorn running on http://0.0.0.0:8000"
- [ ] Keep this terminal window open

### Testing (New Terminal)
- [ ] Open new PowerShell window in project directory
- [ ] Activate virtual environment: `.\venv\Scripts\Activate.ps1`
- [ ] Open test_server.py in editor
- [ ] Update credentials in test_server.py (lines 21-25)
- [ ] Run: `python test_server.py`
- [ ] Verify all tests pass with ✓ marks

### API Documentation
- [ ] Open browser to http://localhost:8000
- [ ] Verify server info page loads
- [ ] Open http://localhost:8000/docs
- [ ] Verify Swagger UI documentation loads
- [ ] See 8+ endpoints listed

### Manual API Testing
- [ ] In Swagger UI, expand `POST /api/authenticate`
- [ ] Click "Try it out"
- [ ] Enter your credentials in the request body
- [ ] Click "Execute"
- [ ] Verify response: `"status": "authenticated"`
- [ ] Scroll down to `GET /api/service-roots`
- [ ] Click "Try it out" and "Execute"
- [ ] Verify response contains `systems` and `resources` arrays

### Verify Core Functionality
- [ ] Authentication works (returns tokens)
- [ ] Service roots returns data
- [ ] Systems list is not empty
- [ ] Resources list contains link relations
- [ ] Can filter systems by type (PAM or MAM)

## 🔧 Troubleshooting

### If setup.ps1 fails:
```powershell
# Manual setup:
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

### If authentication fails:
- [ ] Double-check credentials in `.env`
- [ ] Verify host is reachable: `ping your-host.avidww.com`
- [ ] Check bearer token is not expired
- [ ] Verify username/password are correct

### If import errors occur:
```powershell
# Reinstall dependencies
pip install --upgrade -r requirements.txt
```

### If server won't start:
- [ ] Check if port 8000 is already in use
- [ ] Try different port in `.env`: `SERVER_PORT=8001`
- [ ] Check Python version: `python --version` (need 3.8+)

## 📚 Next Steps After Setup

### Beginner
1. [ ] Read through README.md
2. [ ] Try all endpoints in Swagger UI
3. [ ] Run examples.py to see usage patterns
4. [ ] Understand authentication flow (see ARCHITECTURE.md)

### Intermediate
5. [ ] Study the code structure (main.py, mcp_server.py, etc.)
6. [ ] Understand how tools are registered
7. [ ] Learn about link relations at https://developer.avid.com/ctms/api/all_linkrels.html
8. [ ] Try making custom API calls via `/api/call` endpoint

### Advanced
9. [ ] Add a new MCP tool (see NEXT_STEPS.md)
10. [ ] Implement folder browsing feature
11. [ ] Add search functionality
12. [ ] Create a simple web UI for the chatbot

## 🎯 Success Indicators

You're ready to move forward when:
- ✅ Server starts and runs without errors
- ✅ You can authenticate successfully
- ✅ Service roots returns your systems
- ✅ You understand the basic flow (auth → service roots → API calls)
- ✅ You can use the Swagger UI to test endpoints

## 📖 Documentation Reference

| File | Use When |
|------|----------|
| **PROJECT_SUMMARY.md** | Overview and quick reference |
| **QUICKSTART.md** | Getting started quickly |
| **README.md** | Detailed documentation and examples |
| **ARCHITECTURE.md** | Understanding system design |
| **NEXT_STEPS.md** | Adding new features |
| **examples.py** | Code usage patterns |

## 🆘 Getting Help

If stuck:
1. Check this checklist for missed steps
2. Review error messages carefully
3. Check the Troubleshooting section above
4. Review README.md for detailed explanations
5. Check MediaCentral docs: https://developer.avid.com/ctms/

## 🎉 Completion

- [ ] All checkboxes above are checked
- [ ] Server is running successfully
- [ ] Authentication works
- [ ] You can make API calls
- [ ] You understand the basic architecture
- [ ] Ready to extend with new features!

---

**Congratulations!** You now have a working MediaCentral MCP Server! 🚀

Next: Start exploring the API and adding your own custom tools.
