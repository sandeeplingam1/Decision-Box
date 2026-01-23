# DecisionBox Setup Guide

This guide provides step-by-step instructions for setting up DecisionBox in different environments.

## Table of Contents

- [Quick Start (Recommended)](#quick-start-recommended)
- [Local Development Setup](#local-development-setup)
- [Production Deployment](#production-deployment)
- [Configuration Guide](#configuration-guide)
- [Troubleshooting](#troubleshooting)

---

## Quick Start (Recommended)

### Prerequisites

- **Docker Desktop** 20.10+
- **Docker Compose** 2.0+
- **Git** (for cloning)
- **OpenAI API Key** (optional, for AI features)

### Installation Steps

**1. Clone the repository:**

```bash
git clone https://github.com/yourusername/DecisionBox.git
cd DecisionBox
```

**2. Run the demo script:**

```bash
chmod +x scripts/demo.sh
./scripts/demo.sh
```

**3. Follow prompts:**

The script will:
- Check for `.env` file (creates from template if missing)
- Ask you to add your OpenAI API key
- Start all services with Docker
- Initialize the database
- Create a demo tenant and API key
- Display your API key and sample commands

**4. Verify installation:**

```bash
# Check API health
curl http://localhost:8000/health

# Expected output:
# {"status":"healthy","service":"DecisionBox","version":"1.0.0"}
```

**5. Access documentation:**

Open your browser to:
- **Interactive API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Your First Decision

Use the API key provided by the demo script:

```bash
export API_KEY="your-api-key-from-demo"

curl -X POST http://localhost:8000/v1/decisions \
  -H "X-API-Key: $API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "demo-tenant",
    "decision_type": "alert_triage",
    "actor": "demo-user",
    "context": {
      "alert_severity": "high",
      "service": "payment-api",
      "error_rate": 0.15
    },
    "options": [
      {"id": "escalate", "label": "Escalate to on-call"},
      {"id": "investigate", "label": "Auto-investigate"}
    ]
  }'
```

---

## Local Development Setup

For developers who want to run DecisionBox natively (without Docker) or contribute to the project.

### Prerequisites

- **Python 3.11+**
- **PostgreSQL 14+**
- **Redis 7+**
- **pip** and **virtualenv**

### Step 1: Install Dependencies

**macOS:**
```bash
# Install PostgreSQL
brew install postgresql@14
brew services start postgresql@14

# Install Redis
brew install redis
brew services start redis
```

**Ubuntu/Debian:**
```bash
# Install PostgreSQL
sudo apt update
sudo apt install postgresql postgresql-contrib

# Install Redis
sudo apt install redis-server
sudo systemctl start redis-server
```

### Step 2: Setup Python Environment

```bash
# Clone repository
git clone https://github.com/yourusername/DecisionBox.git
cd DecisionBox

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file
nano .env  # or use your preferred editor
```

**Required values:**
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/decisionbox
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-random-secret-key-at-least-32-chars
OPENAI_API_KEY=sk-your-openai-api-key  # Optional
```

### Step 4: Initialize Database

```bash
# Create database
createdb decisionbox

# Run initialization
python -c "
from backend.database import init_db
from backend.models import Tenant, ApiKey
from backend.database import SessionLocal

# Initialize tables
init_db()
print('✅ Database tables created')

# Create demo tenant
db = SessionLocal()
tenant = Tenant(id='demo-tenant', name='Demo Company', is_active=True)
db.add(tenant)

api_key = ApiKey(
    key=ApiKey.generate_key('dbx_'),
    tenant_id='demo-tenant',
    name='Demo API Key',
    is_active=True
)
db.add(api_key)
db.commit()

print(f'✅ Demo tenant created')
print(f'API Key: {api_key.key}')
db.close()
"
```

### Step 5: Run the Application

```bash
# Start the API server
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Alternative (for production-like testing):**
```bash
# With multiple workers
uvicorn backend.main:app --workers 4 --host 0.0.0.0 --port 8000
```

### Step 6: Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-cov

# Run tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=html
open htmlcov/index.html  # View coverage report
```

---

## Production Deployment

### Option 1: Docker Compose (Recommended)

**1. Prepare environment:**

```bash
# Create production .env file
cp .env.example .env

# Edit with production values
nano .env
```

**Production .env settings:**
```bash
# Use strong secret key (generate with: openssl rand -hex 32)
SECRET_KEY=your-production-secret-key-min-32-chars

# Production database
DATABASE_URL=postgresql://user:password@db-host:5432/decisionbox

# Production Redis
REDIS_URL=redis://redis-host:6379/0

# OpenAI
OPENAI_API_KEY=sk-your-production-key

# Security
RATE_LIMIT_PER_MINUTE=100
RATE_LIMIT_PER_HOUR=2000
CORS_ORIGINS=["https://yourdomain.com"]

# Logging
LOG_LEVEL=INFO
```

**2. Start services:**

```bash
docker-compose up -d
```

**3. Initialize database:**

```bash
# Run initialization script
docker-compose exec backend python -c "
from backend.database import init_db
init_db()
print('Database initialized')
"
```

**4. Create production tenant:**

```bash
docker-compose exec backend python -c "
from backend.models import Tenant, ApiKey
from backend.database import SessionLocal

db = SessionLocal()
tenant = Tenant(id='your-company', name='Your Company', is_active=True)
db.add(tenant)

api_key = ApiKey(
    key=ApiKey.generate_key('dbx_'),
    tenant_id='your-company',
    name='Production API Key',
    is_active=True
)
db.add(api_key)
db.commit()

print(f'Production API Key: {api_key.key}')
# SAVE THIS KEY SECURELY!
db.close()
"
```

### Option 2: Kubernetes (Advanced)

Create Kubernetes manifests:

**decisionbox-deployment.yaml:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: decisionbox
spec:
  replicas: 3
  selector:
    matchLabels:
      app: decisionbox
  template:
    metadata:
      labels:
        app: decisionbox
    spec:
      containers:
      - name: decisionbox
        image: decisionbox:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: decisionbox-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: decisionbox-secrets
              key: redis-url
```

### Reverse Proxy Setup (HTTPS)

**nginx configuration:**

```nginx
upstream decisionbox {
    server localhost:8000;
}

server {
    listen 443 ssl http2;
    server_name api.yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://decisionbox;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Configuration Guide

### Environment Variables Reference

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DATABASE_URL` | ✅ Yes | - | PostgreSQL connection string |
| `REDIS_URL` | ✅ Yes | - | Redis connection string |
| `SECRET_KEY` | ✅ Yes | - | Secret key for JWT (32+ chars) |
| `OPENAI_API_KEY` | ❌ No | - | OpenAI API key for AI features |
| `OPENAI_MODEL` | ❌ No | `gpt-4-turbo-preview` | AI model to use |
| `RATE_LIMIT_PER_MINUTE` | ❌ No | `60` | Max requests per minute |
| `RATE_LIMIT_PER_HOUR` | ❌ No | `1000` | Max requests per hour |
| `CORS_ORIGINS` | ❌ No | `["http://localhost:3000"]` | Allowed CORS origins |
| `LOG_LEVEL` | ❌ No | `INFO` | Logging level |
| `ENABLE_AI_REASONING` | ❌ No | `true` | Enable/disable AI |
| `ENABLE_AUDIT_LOGGING` | ❌ No | `true` | Enable/disable audit logs |

### Database Configuration

**Connection String Format:**
```
postgresql://username:password@hostname:port/database
```

**Examples:**
- Local: `postgresql://postgres:postgres@localhost:5432/decisionbox`
- Docker: `postgresql://postgres:postgres@postgres:5432/decisionbox`
- AWS RDS: `postgresql://admin:password@dbinstance.region.rds.amazonaws.com:5432/decisionbox`

### Redis Configuration

**Connection String Format:**
```
redis://hostname:port/database
```

**Examples:**
- Local: `redis://localhost:6379/0`
- Docker: `redis://redis:6379/0`
- AWS ElastiCache: `redis://clustername.region.cache.amazonaws.com:6379/0`

---

## Troubleshooting

### Issue: Health check returns 404

**Cause:** API server not running or wrong URL

**Solution:**
```bash
# Check if server is running
docker-compose ps

# Check logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

### Issue: Database connection error

**Cause:** PostgreSQL not running or incorrect credentials

**Solution:**
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Test connection
docker exec -it decisionbox-postgres \
  psql -U postgres -d decisionbox -c '\l'

# Check DATABASE_URL in .env
grep DATABASE_URL .env
```

### Issue: API returns 401 Unauthorized

**Cause:** Missing or invalid API key

**Solution:**
```bash
# Verify API key exists
docker exec -it decisionbox-postgres \
  psql -U postgres -d decisionbox \
  -c "SELECT key, is_active FROM api_keys;"

# Create new API key if needed
# (see production deployment steps above)
```

### Issue: Low confidence scores

**Cause:** AI not enabled or insufficient context

**Solution:**
```bash
# Check if OpenAI key is set
grep OPENAI_API_KEY .env

# Verify AI is enabled
grep ENABLE_AI_REASONING .env

# Add more context fields to your decision request
```

### Issue: Rate limit errors (429)

**Cause:** Too many requests

**Solution:**
```bash
# Increase limits in .env
RATE_LIMIT_PER_MINUTE=120
RATE_LIMIT_PER_HOUR=5000

# Restart services
docker-compose restart backend
```

### Issue: Slow responses

**Cause:** Database not optimized or AI timeout

**Solution:**
```bash
# Check database indexes
docker exec -it decisionbox-postgres \
  psql -U postgres -d decisionbox \
  -c "SELECT schemaname, tablename, indexname \
      FROM pg_indexes WHERE schemaname = 'public';"

# Adjust AI timeout in .env
OPENAI_MAX_TOKENS=1000  # Reduce for faster responses
```

---

## Next Steps

After successful setup:

1. **Read the API docs**: http://localhost:8000/docs
2. **Create policies**: See [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
3. **Submit feedback**: Test the learning loop
4. **Check metrics**: Monitor adoption and success rates
5. **Review architecture**: Understand the system design in [ARCHITECTURE.md](ARCHITECTURE.md)

## Getting Help

- 📖 **Documentation**: [docs/](../docs/)
- 🐛 **Bug Reports**: [GitHub Issues](https://github.com/yourusername/DecisionBox/issues)
- 💬 **Questions**: [GitHub Discussions](https://github.com/yourusername/DecisionBox/discussions)
- 📧 **Email**: support@decisionbox.dev

---

**Happy decision making!** 🚀
