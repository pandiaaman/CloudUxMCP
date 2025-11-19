# How to Use the MediaCentral MCP Server

## ✅ Setup Complete!

Your authentication is working and you have access to:
- **20 systems** (3 PAM, 3 MAM, 14 other services)
- **91 resource operations** (API endpoints)

---

## 🚀 Starting the Server

### Method 1: Direct Python
```powershell
C:/Users/aman.pandia/workspace/mcpserver/.venv/Scripts/python.exe main.py
```

### Method 2: Uvicorn (recommended for development)
```powershell
C:/Users/aman.pandia/workspace/mcpserver/.venv/Scripts/python.exe -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at: **http://localhost:8000**

---

## 📖 Using the API

### 1. Interactive API Documentation
Open your browser to: **http://localhost:8000/docs**

This provides a Swagger UI where you can:
- See all available endpoints
- Test each endpoint with "Try it out" button
- See request/response examples

### 2. REST API Endpoints

#### Authentication (Already configured in .env)
The server uses your credentials from `.env` file automatically.

#### Get Service Roots
```bash
GET http://localhost:8000/api/service-roots
```
Returns all systems and resources.

#### Get All Systems
```bash
GET http://localhost:8000/api/systems
```

#### Get PAM Systems Only
```bash
GET http://localhost:8000/api/systems?system_type=interplay-pam
```

#### Get MAM Systems Only
```bash
GET http://localhost:8000/api/systems?system_type=interplay-mam
```

#### Get All Resources
```bash
GET http://localhost:8000/api/resources
```

#### Get Specific Resource
```bash
GET http://localhost:8000/api/resources?resource_name=loc:root-item
```

#### Make Custom API Call
```bash
POST http://localhost:8000/api/call
Content-Type: application/json

{
  "url": "https://mun-esx6-ux.global.avidww.com/pamctc/locations/folders/%2F",
  "method": "GET",
  "params": {
    "offset": 0,
    "limit": 25
  }
}
```

---

## 🤖 Using MCP Tools

The server provides 8 MCP tools that AI assistants can use:

### 1. `authenticate`
Authenticate with MediaCentral (already done via .env).

### 2. `check_auth_status`
Check if authenticated.

### 3. `get_service_roots`
Get all systems and resources.

### 4. `get_systems`
List all available systems.

### 5. `get_systems_by_type`
Filter systems by type (e.g., "interplay-pam").

### 6. `get_resources`
Get all available resource operations.

### 7. `get_resource_by_name`
Get a specific resource (e.g., "loc:root-item").

### 8. `make_api_call`
Make a custom authenticated API call.

---

## 🧪 Testing

### Quick Authentication Test
```powershell
C:/Users/aman.pandia/workspace/mcpserver/.venv/Scripts/python.exe test_auth.py
```

### Complete System Test
```powershell
C:/Users/aman.pandia/workspace/mcpserver/.venv/Scripts/python.exe test_complete.py
```

---

## 📊 Your Available Systems

### PAM Systems (Production Asset Management)
1. **KW-VM-27** - Version 4.7.0.14300
2. **MUN-ESX8-IE** - Version 4.7.0.14300
3. **MUN-ESX6-IE** - Version 4.7.1.14330

### MAM Systems (Media Asset Management)
1. **mun-esx8-mam** - Version 8.3
2. **mun-esx14-am** - Version 8.4
3. **mun-esx10-am1** - Version 8.4

### Other Services (14 systems)
- Hoverscrub (3 instances)
- Draft Sequence Service
- Wolftech News
- Asset Logger
- CTMS Datamodel Aggregator
- iNews systems (3)
- STT Repository
- Nexis
- Thumbnail Cache
- Story Sequence API

---

## 💡 Example Use Cases

### 1. Browse a PAM System
```python
# Get PAM systems
GET /api/systems?system_type=interplay-pam

# Get root location for browsing
GET /api/resources?resource_name=loc:root-item

# Call the location URL
POST /api/call
{
  "url": "<href from loc:root-item>",
  "method": "GET"
}
```

### 2. Search for Assets
```python
# Get search resource
GET /api/resources?resource_name=loc:simple-search

# Perform search
POST /api/call
{
  "url": "<href from loc:simple-search>",
  "method": "GET",
  "params": {
    "query": "your search term"
  }
}
```

### 3. Get Asset Attributes
```python
# Get attributes resource
GET /api/resources?resource_name=aa:attributes-by-id

# Get asset attributes
POST /api/call
{
  "url": "<href with asset ID>",
  "method": "GET"
}
```

---

## 🔧 Configuration

Your credentials are stored in `.env`:

```env
MCS_HOST=mun-esx6-ux.global.avidww.com
MCS_USER=svcadmin@domain.com
MCS_PASSWORD=Nxn12345!
BEARER_TOKEN=Basic Y29t...
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

**Important:** Never commit `.env` to version control!

---

## 📝 Next Steps

1. **Start the server**: `python main.py`
2. **Open API docs**: http://localhost:8000/docs
3. **Test endpoints**: Try GET /api/systems
4. **Explore resources**: Check available operations
5. **Build features**: Add custom tools (see NEXT_STEPS.md)

---

## 🆘 Troubleshooting

### Server won't start
- Check if port 8000 is available
- Verify Python environment is activated
- Check `.env` file exists

### Authentication fails
- Verify credentials in `.env`
- Check BEARER_TOKEN is correct
- Ensure host is accessible

### No systems returned
- Check network connectivity
- Verify user has permissions
- Check host URL is correct

---

## 📚 Documentation Files

- **README.md** - Complete documentation
- **QUICKSTART.md** - Fast setup guide
- **ARCHITECTURE.md** - System architecture
- **NEXT_STEPS.md** - How to extend
- **PROJECT_SUMMARY.md** - Overview
- **USAGE.md** - This file

---

## ✨ You're Ready!

Your MCP server is fully functional and tested. Start exploring your MediaCentral systems!

```powershell
# Start the server
python main.py

# In another terminal, test it
curl http://localhost:8000/api/systems
```

Happy coding! 🚀
