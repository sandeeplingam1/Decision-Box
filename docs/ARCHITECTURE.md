# DecisionBox Architecture

## System Overview

DecisionBox is an industry-standard decision engine built as a **stateless REST API** with **persistent storage** for decisions, policies, and audit logs. It uses AI (OpenAI GPT-4) to analyze context and recommend optimal actions while enforcing governance policies.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                             │
│  (Your Applications, Services, Tools)                           │
└──────────────────────┬──────────────────────────────────────────┘
                       │ HTTPS REST API
                       │ (API Key Auth)
                       │
┌──────────────────────▼──────────────────────────────────────────┐
│                      API Gateway Layer                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │            FastAPI Application (main.py)                  │  │
│  └──────┬────────────────────────────────────────────┬───────┘  │
│         │                                             │           │
│    ┌────▼───────┐                              ┌─────▼──────┐   │
│    │   CORS     │                              │  Rate      │   │
│    │ Middleware │                              │  Limiting  │   │
│    └────┬───────┘                              └─────┬──────┘   │
│         │                                             │           │
│    ┌────▼───────────────────────────────────────────▼──────┐   │
│    │        Audit Logging Middleware                       │   │
│    └───────────────────────────┬───────────────────────────┘   │
└────────────────────────────────┼───────────────────────────────┘
                                 │
┌────────────────────────────────▼───────────────────────────────┐
│                      Router Layer                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │Decisions │  │ Feedback │  │ Policies │  │  Audit   │     │
│  │ Router   │  │  Router  │  │  Router  │  │  Router  │     │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘     │
│       │             │              │              │            │
└───────┼─────────────┼──────────────┼──────────────┼───────────┘
        │             │              │              │
┌───────▼─────────────▼──────────────▼──────────────▼───────────┐
│                    Service Layer                              │
│  ┌──────────────────────┐   ┌──────────────────────┐        │
│  │   DecisionEngine     │   │   PolicyEnforcer     │        │
│  │  - Make decisions    │   │  - Filter options    │        │
│  │  - Store results     │   │  - Validate rules    │        │
│  │  - Coordinate flow   │   │  - PII sanitization  │        │
│  └──────────┬───────────┘   └─────────┬────────────┘        │
│             │                          │                      │
│  ┌──────────▼──────────────────────────▼────────────┐       │
│  │              AI Layer                             │       │
│  │  ┌─────────────┐  ┌─────────────┐  ┌──────────┐ │       │
│  │  │ LLM Client  │  │  Prompts    │  │Confidence│ │       │
│  │  │ (OpenAI)    │  │  Templates  │  │  Scorer  │ │       │
│  │  └─────────────┘  └─────────────┘  └──────────┘ │       │
│  └───────────────────────────────────────────────────┘       │
└───────────────────────────┬───────────────────────────────────┘
                            │
┌───────────────────────────▼───────────────────────────────────┐
│                    Data Layer                                 │
│  ┌──────────────────────┐         ┌──────────────────────┐  │
│  │    PostgreSQL        │         │       Redis          │  │
│  │  - Decisions         │         │  - Rate limiting     │  │
│  │  - Feedback          │         │  - Cache             │  │
│  │  - Policies          │         │  - Session store     │  │
│  │  - Audit Logs        │         └──────────────────────┘  │
│  │  - Tenants           │                                    │
│  │  - API Keys          │                                    │
│  └──────────────────────┘                                    │
└───────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

### 1. API Gateway Layer

**FastAPI Application** (`main.py`)
- Request routing
- Global exception handling
- Lifespan management (startup/shutdown)
- OpenAPI documentation generation

**Middleware Stack**
- **CORS Middleware**: Cross-origin security
- **Rate Limiter**: Redis-based request throttling
- **Audit Logger**: Automatic compliance logging

### 2. Router Layer

**Decision Router** (`routers/decisions.py`)
- `POST /v1/decisions` - Create decision
- `GET /v1/decisions/{id}` - Retrieve decision

**Feedback Router** (`routers/feedback.py`)
- `POST /v1/feedback` - Submit outcome

**Policy Router** (`routers/policies.py`)
- `GET /v1/policies` - List policies
- `POST /v1/policies` - Create/update policy

**Audit Router** (`routers/audit.py`)
- `GET /v1/audit-logs` - Query audit trail

**Metrics Router** (`routers/metrics.py`)
- `GET /v1/metrics` - Get analytics

### 3. Service Layer

**DecisionEngine** (`services/decision_engine.py`)

Orchestrates the decision-making process:

1. Retrieve active policy
2. Sanitize context (PII)
3. Filter options by policy
4. Call AI for recommendation
5. Calculate calibrated confidence
6. Validate against policy
7. Store decision record
8. Return response

**PolicyEnforcer** (`services/policy_enforcer.py`)

Enforces governance:

- Load policies from database
- Filter options (allowlist/denylist)
- Validate recommendations
- Determine approval requirements
- Sanitize PII (email, IP)

### 4. AI Layer

**LLMClient** (`ai/llm_client.py`)

OpenAI integration:

- Structured prompts
- JSON output parsing
- Retry logic (exponential backoff)
- Fallback decision making

**Prompts** (`ai/prompts.py`)

Prompt engineering:

- System prompts
- Decision-type specific instructions
- Evidence extraction prompts

**ConfidenceScorer** (`ai/confidence_scorer.py`)

Confidence calibration:

- Context completeness assessment
- Historical accuracy lookup
- Confidence adjustment
- Approval threshold checking

### 5. Data Layer

**PostgreSQL Tables**

```sql
tenants           -- Multi-tenant isolation
  ├── api_keys    -- Authentication
  ├── policies    -- Governance rules
  └── decisions   -- Decision records
        └── feedback  -- Outcome signals

audit_logs        -- Compliance tracking
webhooks          -- Async notifications
events            -- External data ingestion
connectors        -- Integration configs
```

**Redis**

- Rate limiting counters (key: `rate_limit:{tenant}:{window}`)
- Celery broker/backend
- Future: session caching

## Data Flow

### Decision Request Flow

```
1. Client → POST /v1/decisions
2. API Key Auth → Verify tenant
3. Rate Limiter → Check limits
4. Audit Middleware → Start logging
5. Decision Router → Parse request
6. Decision Engine →
   a. Get active policy
   b. Sanitize PII in context
   c. Filter options by policy
   d. Generate AI prompt
   e. Call OpenAI API
   f. Parse AI response
   g. Calculate confidence
   h. Validate policy compliance
   i. Store decision record
7. Audit Middleware → Complete log
8. Response → Return to client
```

### Feedback Loop

```
1. Client → POST /v1/feedback
2. Verify decision exists + tenant match
3. Store feedback record
4. Link to decision via decision_id
5. Future: Trigger learning pipeline
```

### Policy Enforcement

```
Pre-Decision:
  → Load policy for (tenant, decision_type)
  → Sanitize PII from context
  → Filter options: remove denylisted, keep allowlisted

Post-Decision:
  → Validate recommended_option in allowed set
  → Check confidence >= min_threshold
  → Determine if approval required:
      - Always if policy.require_human_approval
      - If confidence < approval_threshold
```

## Security Model

### Multi-Tenancy

- **Tenant Isolation**: All data queries filtered by `tenant_id`
- **API Key Mapping**: Each API key maps to ONE tenant
- **No Cross-Tenant Access**: Enforced at auth layer

### Authentication

```
X-API-Key header
    ↓
Lookup in api_keys table
    ↓
Verify is_active = true
    ↓
Load tenant
    ↓
Verify tenant.is_active = true
    ↓
Return AuthContext(tenant_id, api_key)
```

### Rate Limiting

```
Redis-based sliding window:
  - rate_limit:{tenant}:minute → 60 requests
  - rate_limit:{tenant}:hour → 1000 requests
  
On exceeded: HTTP 429 Too Many Requests
```

### PII Handling

Automatic sanitization via policies:

```python
if policy.pii_handling_rules:
  - strip_emails: Replace with [EMAIL]
  - anonymize_ips: Replace with XXX.XXX.XXX.XXX
  - redact_fields: Replace with [REDACTED]
```

## Scalability Considerations

### Horizontal Scaling

- **Stateless API**: No session storage, scale with load balancer
- **Database Connection Pooling**: 20 connections per instance
- **Redis for shared state**: Rate limits, cache

### Performance Optimizations

- **Database Indexes**:
  - `idx_decision_tenant_type` - Fast policy lookup
  - `idx_audit_tenant_timestamp` - Fast audit queries
  - `idx_feedback_decision` - Fast feedback joins

- **Async Tasks**: Celery for webhooks (non-blocking)
- **Connection Pooling**: PostgreSQL pool_size=20

### Monitoring Points

- API latency (processing_time_ms in responses)
- Database query times
- OpenAI API latency
- Rate limit hit rate
- Error rates (500s)
- Decision adoption rate

## Technology Choices

| Component | Choice | Rationale |
|-----------|--------|-----------|
| **API Framework** | FastAPI | Async, auto-docs, Pydantic validation |
| **Database** | PostgreSQL | ACID, JSON support, proven at scale |
| **Cache/Queue** | Redis | Fast, simple, multi-purpose |
| **AI** | OpenAI GPT-4 | Best reasoning, structured output |
| **ORM** | SQLAlchemy | Mature, flexible, migration support |
| **Validation** | Pydantic | Type safety, auto-validation |
| **Container** | Docker | Consistent deployment |
| **Task Queue** | Celery | Industry standard, Redis integration |

## Extension Points

### Adding New Decision Types

1. Add prompt template in `ai/prompts.py`
2. Create policy for decision type
3. No code changes required!

### Adding Connectors

1. Implement `connectors/base.py` interface
2. Add connector config to database
3. Trigger from decision completion

### Adding Webhooks

1. Register webhook URL via API
2. Celery task dispatches on decision
3. Retry with exponential backoff

---

**Design Philosophy**: Industry-standard architecture that enterprises recognize and trust. Simple to understand, easy to deploy, hard to break.
