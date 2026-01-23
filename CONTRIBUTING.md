# Contributing to DecisionBox

Thank you for your interest in contributing to DecisionBox! This document provides guidelines and instructions for contributing.

## Development Setup

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Git
- OpenAI API key (for AI features)

### Local Development

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/DecisionBox.git
   cd DecisionBox
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development tools
   ```

4. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start services**
   ```bash
   docker-compose up -d postgres redis
   ```

6. **Initialize database**
   ```bash
   chmod +x scripts/init_db.sh
   ./scripts/init_db.sh
   ```

7. **Run the application**
   ```bash
   uvicorn backend.main:app --reload
   ```

## Code Style

We follow PEP 8 and use automated tools:

```bash
# Format code
black backend/ tests/

# Lint
flake8 backend/ tests/

# Type checking
mypy backend/
```

## Testing

### Running Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=backend --cov-report=html

# Specific test file
pytest tests/test_decisions.py -v

# Specific test
pytest tests/test_decisions.py::test_create_decision_success -v
```

### Writing Tests

- Place tests in `tests/` directory
- Name test files `test_*.py`
- Use fixtures for database setup
- Mock external APIs (OpenAI)
- Aim for >80% code coverage

Example:
```python
def test_new_feature(test_db):
    """Test description."""
    # Arrange
    setup_data()
    
    # Act
    result = perform_action()
    
    # Assert
    assert result.status_code == 200
```

## Pull Request Process

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Write code
   - Add tests
   - Update documentation

3. **Run tests and linters**
   ```bash
   black backend/ tests/
   flake8 backend/ tests/
   pytest tests/ -v
   ```

4. **Commit with clear messages**
   ```bash
   git commit -m "Add feature: brief description
   
   - Detailed point 1
   - Detailed point 2
   
   Fixes #123"
   ```

5. **Push and create PR**
   ```bash
   git push origin feature/your-feature-name
   ```

6. **PR Requirements**
   - Clear description of changes
   - Link to related issues
   - Tests pass
   - Code coverage maintained or improved
   - Documentation updated

## Project Structure

```
DecisionBox/
├── backend/           # Main application code
│   ├── ai/           # AI/LLM integration
│   ├── middleware/   # API middleware
│   ├── routers/      # API endpoints
│   ├── schemas/      # Pydantic models
│   └── services/     # Business logic
├── tests/            # Test suite
├── scripts/          # Utility scripts
└── docs/            # Documentation
```

## Areas for Contribution

### High Priority

- [ ] Slack connector implementation
- [ ] Jira connector implementation
- [ ] Webhook management endpoints
- [ ] Event ingestion endpoints
- [ ] Integration tests
- [ ] Admin console (React/Vue)

### Medium Priority

- [ ] Prometheus metrics export
- [ ] OpenTelemetry tracing
- [ ] Additional LLM providers (Anthropic, local models)
- [ ] Advanced confidence scoring
- [ ] A/B testing framework

### Documentation

- [ ] Tutorial videos
- [ ] More example use cases
- [ ] Deployment guides (AWS, GCP, Azure)
- [ ] Performance tuning guide

## Reporting Bugs

Use GitHub Issues with:

- **Clear title**: Brief description of issue
- **Environment**: OS, Python version, Docker version
- **Steps to reproduce**: Numbered list
- **Expected behavior**: What should happen
- **Actual behavior**: What actually happens
- **Logs**: Relevant error messages
- **Screenshots**: If UI-related

Template:
```markdown
## Bug Description
Brief description

## Environment
- OS: macOS 14.0
- Python: 3.11.7
- Docker: 24.0.0

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Logs
```
paste logs here
```

## Feature Requests

Use GitHub Discussions with:

- **Use case**: What problem does this solve?
- **Proposed solution**: How should it work?
- **Alternatives**: Other approaches considered
- **Additional context**: Examples, mockups, etc.

## Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers
- Provide constructive feedback
- Focus on what's best for the community
- Show empathy

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Personal or political attacks
- Publishing others' private information

## Questions?

- **General questions**: GitHub Discussions
- **Bug reports**: GitHub Issues
- **Security issues**: Email security@decisionbox.dev (do not file public issues)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to DecisionBox! 🚀
