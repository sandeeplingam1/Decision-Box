#!/bin/bash

# DecisionBox One-Command Demo Launcher
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                       DECISIONBOX DEMO                         ║"
echo "║    Industry-Standard Decision Engine with AI Reasoning        ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "✅ Created .env file"
    echo ""
    echo "⚡ IMPORTANT: Edit .env and add your OpenAI API key:"
    echo "   OPENAI_API_KEY=sk-your-key-here"
    echo ""
    read -p "Press Enter after updating .env or press Ctrl+C to exit and update manually..."
else
    echo "✅ Found .env file"
fi

echo ""
echo "🐳 Starting Docker services..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be healthy..."
sleep 5

# Check if services are running
if ! docker-compose ps | grep -q "Up"; then
    echo "❌ Services failed to start. Check logs with: docker-compose logs"
    exit 1
fi

echo "✅ Services are running"

echo ""
echo "🔧 Initializing database and creating demo tenant..."
chmod +x scripts/init_db.sh
./scripts/init_db.sh

echo ""
echo "╔════════════════════════════════════════════════════════════════╗"
echo "║                    🎉 DEMO READY!                              ║"
echo "╚════════════════════════════════════════════════════════════════╝"
echo ""
echo "📍 API Documentation: http://localhost:8000/docs"
echo "📍 Health Check: http://localhost:8000/health"
echo ""
echo "🧪 Try a sample decision request:"
echo ""
echo "curl -X POST http://localhost:8000/v1/decisions \\"
echo "  -H 'X-API-Key: <YOUR_API_KEY_FROM_ABOVE>' \\"
echo "  -H 'Content-Type: application/json' \\"
echo "  -d '{"
echo "    \"tenant_id\": \"demo-tenant\","
echo "    \"decision_type\": \"alert_triage\","
echo "    \"actor\": \"demo-user\","
echo "    \"context\": {"
echo "      \"alert_severity\": \"high\","
echo "      \"service\": \"payment-api\","
echo "      \"error_rate\": 0.15"
echo "    },"
echo "    \"options\": ["
echo "      {\"id\": \"escalate\", \"label\": \"Escalate to on-call\"},"
echo "      {\"id\": \"investigate\", \"label\": \"Auto-investigate\"},"
echo "      {\"id\": \"ignore\", \"label\": \"Mark as false positive\"}"
echo "    ]"
echo "  }'"
echo ""
echo "📊 Useful commands:"
echo "  - View logs: docker-compose logs -f backend"
echo "  - Stop demo: docker-compose down"
echo "  - Restart: docker-compose restart backend"
echo ""
echo "Happy decision making! 🚀"
