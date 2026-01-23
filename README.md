<div align="center">

# DecisionBox

### Enterprise-Grade AI Decision Engine

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)

**Plug-and-play AI decision engine delivering intelligent recommendations with governance, auditability, and measurable ROI**

[Quick Start](#-quick-start) • [Features](#-features) • [API Docs](#-api-documentation) • [Architecture](docs/ARCHITECTURE.md) • [Contributing](CONTRIBUTING.md)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Quick Start](#-quick-start)
- [Use Cases](#-use-cases)
- [API Usage](#-api-usage)
- [Configuration](#-configuration)
- [Deployment](#-deployment)
- [Documentation](#-documentation)
- [Contributing](#-contributing)
- [License](#-license)

## 🎯 Overview

DecisionBox is an **industry-standard decision engine** designed for enterprises that need intelligent, auditable, and governed decision-making at scale. It analyzes context, evaluates options, and recommends optimal actions using AI-powered reasoning.

### Why DecisionBox?

- 🤖 **AI-Powered**: Leverages GPT-4 for intelligent decision reasoning
- 🛡️ **Enterprise-Ready**: Multi-tenant, secure, with complete audit trails
- 📊 **Measurable**: Built-in metrics prove ROI and track adoption
- 🔒 **Governed**: Policy-based guardrails ensure safety and compliance
- ⚡ **Fast**: Sub-500ms decision latency for typical requests
- 🐳 **Easy Deploy**: One-command Docker setup

## ✨ Features

### Core Decision Engine

- ✅ **AI-Powered Recommendations** - GPT-4-based reasoning with confidence scores
- ✅ **Clear Explanations** - Every decision comes with evidence and reasoning
- ✅ **Multiple Decision Types** - Alert triage, ticket prioritization, risk assessment, and more
- ✅ **Graceful Fallback** - Heuristic-based decisions when AI is unavailable

### Enterprise Governance

- ✅ **Policy Enforcement** - Allowlists, denylists, and approval thresholds
- ✅ **Human-in-the-Loop** - Automatic approval workflows for low-confidence decisions
- ✅ **PII Handling** - Automatic sanitization of emails, IPs, and sensitive data
- ✅ **Version Control** - Track policy changes over time

### Audit & Compliance

- ✅ **Complete Audit Trail** - Every decision logged with full context
- ✅ **Actor Tracking** - Know who made each request
- ✅ **Searchable Logs** - Filter by tenant, actor, action, time range
- ✅ **Trace IDs** - Debug distributed workflows end-to-end

### ROI Metrics

- ✅ **Adoption Rate** - Track decision usage
- ✅ **Success Metrics** - Learn from feedback
- ✅ **Override Tracking** - Understand human disagreement
- ✅ **Performance Stats** - Monitor system health

### Security & Scale

- ✅ **Multi-Tenant** - Complete data isolation
- ✅ **API Key Auth** - Simple, scalable authentication
- ✅ **Rate Limiting** - Redis-based request throttling
- ✅ **Horizontal Scaling** - Stateless design for load balancing

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)
- OpenAI API key (optional, for AI features)

### One-Command Setup

```bash
git clone https://github.com/yourusername/DecisionBox.git
cd DecisionBox
chmod +x scripts/demo.sh
./scripts/demo.sh
```

**That's it!** The script will:
1. ✅ Create environment configuration
2. ✅ Start PostgreSQL and Redis
3. ✅ Initialize database with migrations
4. ✅ Create demo tenant and API key
5. ✅ Launch the API server

### Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# Interactive API docs
open http://localhost:8000/docs
```

### Your First Decision

```bash
curl -X POST http://localhost:8000/v1/decisions \
  -H "X-API-Key: YOUR_API_KEY_FROM_DEMO_SCRIPT" \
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
      {"id": "investigate", "label": "Auto-investigate"},
      {"id": "ignore", "label": "Mark as false positive"}
    ]
  }'
```

**Response:**
```json
{
  "decision_id": "dec_abc123",
  "recommended_option_id": "escalate",
  "confidence": 0.87,
  "explanation": "High error rate (15%) on critical payment service requires immediate escalation",
  "evidence": [...],
  "required_approval": false
}
```

📖 **For detailed setup instructions, see [SETUP.md](docs/SETUP.md)**

## 🎯 Use Cases

DecisionBox excels at these common enterprise workflows:

| Use Case | Decision Type | Example Question |
|----------|---------------|------------------|
| **Security/Ops** | `alert_triage` | Which alert needs immediate attention? |
| **ITSM** | `ticket_prioritization` | Which support ticket should we handle next? |
| **Risk Management** | `risk_assessment` | Which vulnerability is highest priority? |
| **Customer Support** | `customer_support` | What's the best response for this inquiry? |
| **Sales** | `sales_prioritization` | Which lead should I focus on today? |
| **Engineering** | `issue_prioritization` | Which bug/PR is most urgent? |

## 📡 API Usage

### Core Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| `POST` | `/v1/decisions` | Make a decision |
| `GET` | `/v1/decisions/{id}` | Retrieve decision record |
| `POST` | `/v1/feedback` | Submit outcome for learning |
| `GET/POST` | `/v1/policies` | Manage governance policies |
| `GET` | `/v1/audit-logs` | Query audit trail |
| `GET` | `/v1/metrics` | Get analytics and ROI metrics |

### Example: Create a Policy

```bash
curl -X POST http://localhost:8000/v1/policies \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "decision_type": "alert_triage",
    "allowlist_actions": ["escalate", "investigate"],
    "min_confidence_threshold": 0.7,
    "approval_confidence_threshold": 0.5
  }'
```

### Example: Submit Feedback

```bash
curl -X POST http://localhost:8000/v1/feedback \
  -H "X-API-Key: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "decision_id": "dec_abc123",
    "outcome": "success",
    "signals": {
      "resolution_time_minutes": 15,
      "root_cause_found": true
    }
  }'
```

📖 **Full API documentation: http://localhost:8000/docs**

## ⚙️ Configuration

### Environment Variables

Create a `.env` file from the template:

```bash
cp .env.example .env
```

**Required Settings:**
```bash
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/decisionbox
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-change-in-production
```

**AI Configuration (Optional):**
```bash
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_MODEL=gpt-4-turbo-preview
ENABLE_AI_REASONING=true
```

**Security Settings:**
```bash
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
CORS_ORIGINS=["http://localhost:3000"]
```

📖 **See [docs/CONFIGURATION.md](docs/CONFIGURATION.md) for all options**

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│          Client Applications                │
└──────────────────┬──────────────────────────┘
                   │ REST API (API Key Auth)
┌──────────────────▼──────────────────────────┐
│         FastAPI Application                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │Decision  │  │  Policy  │  │  Audit   │ │
│  │Engine    │  │ Enforcer │  │  Logger  │ │
│  └────┬─────┘  └────┬─────┘  └──────────┘ │
│       └────────────►│AI/LLM Layer         │ │
└─────────────────────┼─────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
┌───────▼──────┐           ┌────────▼─────┐
│ PostgreSQL   │           │    Redis     │
│  (Primary)   │           │(Rate Limit)  │
└──────────────┘           └──────────────┘
```

📖 **See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details**

## 🐳 Deployment

### Docker Production Deployment

```bash
# Build production image
docker build -f backend/Dockerfile -t decisionbox:latest .

# Run with docker-compose
docker-compose up -d
```

### Production Checklist

- [ ] Set strong `SECRET_KEY` in environment
- [ ] Configure production database with backups
- [ ] Add valid OpenAI API key
- [ ] Set up reverse proxy (nginx/Traefik) for HTTPS
- [ ] Configure monitoring and alerting
- [ ] Enable rate limiting appropriate for your scale
- [ ] Review and update CORS origins
- [ ] Set up log aggregation

📖 **Deployment guides: [docs/deployment/](docs/deployment/)**

## 📚 Documentation

- **[SETUP.md](docs/SETUP.md)** - Detailed setup instructions
- **[ARCHITECTURE.md](docs/ARCHITECTURE.md)** - System design and components
- **[QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** - Common commands and troubleshooting
- **[API Documentation](http://localhost:8000/docs)** - Interactive Swagger UI
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - Development guide

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage report
pytest tests/ --cov=backend --cov-report=html

# View coverage
open htmlcov/index.html
```

## 🛡️ Security

DecisionBox takes security seriously:

- 🔐 API key authentication
- 🏢 Multi-tenant data isolation
- 🚦 Rate limiting to prevent abuse
- 🔍 Complete audit trails
- 🛡️ PII sanitization
- 📝 Comprehensive logging

**Report security vulnerabilities:** security@decisionbox.dev (do not file public issues)

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Development setup
- Code style guidelines
- Testing requirements
- Pull request process

## 📊 Project Stats

- **Language:** Python 3.11+
- **Framework:** FastAPI
- **Database:** PostgreSQL
- **Cache:** Redis
- **AI:** OpenAI GPT-4
- **Lines of Code:** ~2,400
- **Test Coverage:** Core endpoints tested

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 💬 Support

- 📖 **Documentation:** [docs/](docs/)
- 🐛 **Bug Reports:** [GitHub Issues](https://github.com/yourusername/DecisionBox/issues)
- 💡 **Feature Requests:** [GitHub Discussions](https://github.com/yourusername/DecisionBox/discussions)
- 📧 **Email:** support@decisionbox.dev

## 🙏 Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python SQL toolkit
- [OpenAI](https://openai.com/) - AI-powered reasoning
- [PostgreSQL](https://www.postgresql.org/) - Reliable database
- [Redis](https://redis.io/) - In-memory data store

---

<div align="center">

**Built with ❤️ for enterprises that need intelligent, auditable, and governed decision-making at scale**

[⬆ Back to Top](#decisionbox)

</div>
