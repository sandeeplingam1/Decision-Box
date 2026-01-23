# DecisionBox - Quick Reference Guide

## 🚀 Quick Start

```bash
# 1. Navigate to project
cd DecisionBox

# 2. Run demo (one command)
chmod +x scripts/demo.sh
./scripts/demo.sh

# 3. Access API
open http://localhost:8000/docs
```

## 📡 API Endpoints

### Core Endpoints

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| `POST` | `/v1/decisions` | Make a decision | ✅ API Key |
| `GET` | `/v1/decisions/{id}` | Get decision record | ✅ API Key |
| `POST` | `/v1/feedback` | Submit outcome | ✅ API Key |
| `GET/POST` | `/v1/policies` | Manage policies | ✅ API Key |
| `GET` | `/v1/audit-logs` | Query audit logs | ✅ API Key |
| `GET` | `/v1/metrics` | Get analytics | ✅ API Key |
| `GET` | `/health` | Health check | ❌ Public |

## 💡 Common Use Cases

### 1. Alert Triage

```json
{
  "decision_type": "alert_triage",
  "context": {
    "alert_severity": "high",
    "service": "payment-api",
    "error_rate": 0.15,
    "time_of_day": "3am"
  },
  "options": [
    {"id": "escalate", "label": "Escalate to on-call"},
    {"id": "investigate", "label": "Auto-investigate"},
    {"id": "ignore", "label": "Mark as false positive"}
  ]
}
```

### 2. Ticket Prioritization

```json
{
  "decision_type": "ticket_prioritization",
  "context": {
    "customer_tier": "enterprise",
    "sla_hours_remaining": 2,
    "issue_type": "outage",
    "affected_users": 500
  },
  "options": [
    {"id": "p0", "label": "Critical - immediate"},
    {"id": "p1", "label": "High - 4 hours"},
    {"id": "p2", "label": "Normal - 24 hours"}
  ]
}
```

### 3. Risk Assessment

```json
{
  "decision_type": "risk_assessment",
  "context": {
    "vulnerability_score": 8.5,
    "exploit_available": true,
    "internet_facing": true,
    "data_sensitivity": "PII"
  },
  "options": [
    {"id": "patch_now", "label": "Emergency patch"},
    {"id": "patch_scheduled", "label": "Next maintenance window"},
    {"id": "mitigate", "label": "Apply workaround"}
  ]
}
```

## 🛡️ Policy Examples

### Require Approval for Low Confidence

```json
{
  "decision_type": "alert_triage",
  "approval_confidence_threshold": 0.7
}
```

### Restrict Actions

```json
{
  "decision_type": "customer_support",
  "allowlist_actions": ["respond", "escalate"],
  "denylist_actions": ["auto_close"]
}
```

### PII Handling

```json
{
  "decision_type": "support_ticket",
  "pii_handling_rules": {
    "strip_emails": true,
    "anonymize_ips": true,
    "redact_fields": ["ssn", "credit_card"]
  }
}
```

## 📊 Reading Metrics

```bash
curl http://localhost:8000/v1/metrics?decision_type=alert_triage \
  -H "X-API-Key: YOUR_KEY"
```

**Key Metrics:**
- `total_decisions` - Volume
- `avg_confidence` - System trust
- `success_rate` - % of good outcomes
- `override_rate` - % humans disagreed
- `adoption_rate` - % with feedback

## 🔍 Querying Audit Logs

```bash
# Recent logs
curl "http://localhost:8000/v1/audit-logs?limit=50" \
  -H "X-API-Key: YOUR_KEY"

# Specific actor
curl "http://localhost:8000/v1/audit-logs?actor=user@example.com" \
  -H "X-API-Key: YOUR_KEY"

# Time range
curl "http://localhost:8000/v1/audit-logs?start_date=2024-01-01&end_date=2024-01-31" \
  -H "X-API-Key: YOUR_KEY"
```

## ⚙️ Configuration

### Environment Variables

**Required:**
```bash
DATABASE_URL=postgresql://user:pass@host:5432/decisionbox
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key
```

**Optional (AI):**
```bash
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4-turbo-preview
ENABLE_AI_REASONING=true
```

**Optional (Security):**
```bash
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
CORS_ORIGINS=["http://localhost:3000"]
```

## 🐛 Troubleshooting

### API Returns 401 Unauthorized

**Cause:** Invalid or missing API key

**Fix:**
```bash
# Check API key format
echo $API_KEY  # Should start with dbx_

# Verify in database
docker exec -it decisionbox-postgres psql -U postgres -d decisionbox \
  -c "SELECT key, is_active FROM api_keys WHERE tenant_id='demo-tenant';"
```

### Decision Returns Low Confidence

**Cause:** Incomplete context or ambiguous options

**Fix:**
- Add more context fields
- Make options more distinct
- Check if AI is available (`OPENAI_API_KEY` set)

### Rate Limit Exceeded

**Cause:** Too many requests

**Fix:**
```bash
# Check current limit
grep RATE_LIMIT .env

# Increase limit
RATE_LIMIT_PER_MINUTE=120
RATE_LIMIT_PER_HOUR=2000
```

### Database Connection Error

**Cause:** PostgreSQL not running or wrong credentials

**Fix:**
```bash
# Check if running
docker ps | grep postgres

# Restart services
docker-compose restart postgres

# Check connection
PGPASSWORD=postgres psql -h localhost -U postgres -d decisionbox -c '\l'
```

## 📦 Docker Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f backend

# Restart backend
docker-compose restart backend

# Stop all
docker-compose down

# Rebuild after code changes
docker-compose build backend
docker-compose up -d backend
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=html

# Specific test
pytest tests/test_decisions.py::test_create_decision_success -v
```

## 📈 Monitoring in Production

### Health Checks

```bash
# Simple health
curl http://localhost:8000/health

# Expected output
{"status": "healthy", "service": "DecisionBox", "version": "1.0.0"}
```

### Database Health

```bash
docker exec decisionbox-postgres pg_isready -U postgres
```

### Application Metrics

```bash
# Decision volume
curl http://localhost:8000/v1/metrics \
  -H "X-API-Key: YOUR_KEY" \
  | jq '.total_decisions'

# Success rate
curl http://localhost:8000/v1/metrics \
  -H "X-API-Key: YOUR_KEY" \
  | jq '.success_rate'
```

## 🔐 Security Best Practices

1. **Never commit .env file**
   ```bash
   # Verify it's in .gitignore
   grep ".env" .gitignore
   ```

2. **Rotate API keys regularly**
   ```bash
   # Create new key
   curl -X POST http://localhost:8000/v1/admin/api-keys \
     -H "Authorization: Bearer ADMIN_TOKEN"
   ```

3. **Use HTTPS in production**
   - Add reverse proxy (nginx/Traefik)
   - Obtain SSL certificate (Let's Encrypt)

4. **Backup database**
   ```bash
   # Backup
   docker exec decisionbox-postgres pg_dump -U postgres decisionbox > backup.sql
   
   # Restore
   docker exec -i decisionbox-postgres psql -U postgres decisionbox < backup.sql
   ```

## 🎓 Learning Resources

- **API Docs**: http://localhost:8000/docs (interactive)
- **Architecture**: `docs/ARCHITECTURE.md`
- **Full Guide**: `README.md`
- **Test Examples**: `tests/`

## 🆘 Getting Help

1. Check logs: `docker-compose logs backend`
2. Review audit logs: `GET /v1/audit-logs`
3. Verify environment: `cat .env`
4. Test health: `curl http://localhost:8000/health`

---

**Pro Tip:** Start with the demo script, make a few test decisions, submit feedback, check metrics. This will give you a complete understanding of the system!
