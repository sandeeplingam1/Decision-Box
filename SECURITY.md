# Security Policy

## Supported Versions

DecisionBox is currently in active development. Security updates are provided for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability in DecisionBox, please follow these steps:

### 🚨 DO NOT create a public GitHub issue

Public disclosure of security vulnerabilities puts all users at risk. Instead:

1. **Email us**: Send details to **security@decisionbox.dev**
2. **Include**:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if you have one)
3. **Encryption**: For sensitive reports, use our PGP key (available upon request)

### What to Expect

- **Acknowledgment**: Within 48 hours
- **Initial Assessment**: Within 5 business days
- **Status Updates**: Every 7 days until resolved
- **Resolution**: We aim to patch critical vulnerabilities within 30 days

### Disclosure Policy

- We follow **responsible disclosure**
- Security fixes are released as soon as possible
- Public disclosure occurs after:
  - A fix is available
  - Users have had time to update (typically 7-14 days)
  - Coordinated with the reporter

### Recognition

We maintain a security hall of fame for researchers who responsibly disclose vulnerabilities. With your permission, we will:
- Credit you in release notes
- Add you to our SECURITY_HALL_OF_FAME.md
- Provide a reference letter if requested

## Security Best Practices

### For Users

1. **Protect API Keys**
   - Never commit API keys to version control
   - Rotate keys regularly (every 90 days)
   - Use environment variables, not hard-coded values
   - Store keys in secure secret management systems

2. **Use HTTPS in Production**
   - Always use TLS/SSL
   - Set up a reverse proxy (nginx, Traefik)
   - Use valid certificates (Let's Encrypt)

3. **Update Regularly**
   - Monitor for security releases
   - Apply updates promptly
   - Test updates in staging first

4. **Database Security**
   - Use strong passwords
   - Limit network access
   - Enable encryption at rest
   - Regular backups

5. **Rate Limiting**
   - Configure appropriate limits
   - Monitor for unusual patterns
   - Use IP-based restrictions if needed

### For Developers

1. **Dependencies**
   - Run `pip audit` regularly
   - Update dependencies promptly
   - Review dependency changes

2. **Code Reviews**
   - All changes require review
   - Security-focused review for auth/data handling
   - Use automated security scanning

3. **Testing**
   - Write security tests
   - Test authentication/authorization
   - Validate input sanitization

## Known Security Considerations

### Authentication

- **Current**: API key-based authentication
- **Security**: Keys are hashed in database, validated on each request
- **Limitation**: No OAuth/JWT for user authentication (admin endpoints planned)

### Multi-Tenancy

- **Isolation**: Tenant data is filtered at query level
- **Verification**: API key maps to single tenant
- **Risk**: SQL injection could bypass filters (mitigated by ORM parameterization)

### PII Handling

- **Automatic**: Email and IP sanitization via policies
- **Manual**: Additional fields require policy configuration
- **Audit**: All sanitization logged

### Rate Limiting

- **Implementation**: Redis-based counters
- **Granularity**: Per-tenant, per-minute and per-hour
- **Bypass Risk**: If Redis fails, rate limiting is disabled (fail-open)

## Security Features

✅ **API Key Authentication**: Secure token-based access  
✅ **Multi-Tenant Isolation**: Database-level data separation  
✅ **Rate Limiting**: Prevent abuse and DDoS  
✅ **Audit Logging**: Complete request/response tracking  
✅ **PII Sanitization**: Automatic data redaction  
✅ **Input Validation**: Pydantic schema validation  
✅ **SQL Injection Protection**: ORM parameterization  
✅ **CORS Configuration**: Origin-based access control

## Compliance

DecisionBox is designed with compliance in mind:

- **GDPR**: PII handling and data retention controls
- **SOC 2**: Audit logging for compliance reporting
- **HIPAA**: Configurable PII redaction
- **PCI DSS**: No credit card data storage

**Note**: Compliance certification is the responsibility of the organization deploying DecisionBox.

## Security Roadmap

Future security enhancements:

- [ ] OAuth 2.0 / OIDC support
- [ ] API key scoping (read-only, write-only)
- [ ] Webhook signature verification
- [ ] Field-level encryption
- [ ] Advanced threat detection
- [ ] SOC 2 Type II certification

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [PostgreSQL Security](https://www.postgresql.org/docs/current/security.html)

---

**Last Updated**: January 2024  
**Contact**: security@decisionbox.dev
