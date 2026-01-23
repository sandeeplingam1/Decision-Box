#!/bin/bash

# DecisionBox Database Initialization Script
echo "🔧 Initializing DecisionBox database..."

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL..."
until PGPASSWORD=postgres psql -h localhost -U postgres -c '\l' > /dev/null 2>&1; do
  echo "   PostgreSQL is unavailable - sleeping"
  sleep 2
done

echo "✅ PostgreSQL is ready"

# Create database if it doesn't exist
echo "📦 Creating database..."
PGPASSWORD=postgres psql -h localhost -U postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'decisionbox'" | grep -q 1 || \
PGPASSWORD=postgres psql -h localhost -U postgres -c "CREATE DATABASE decisionbox"

echo "✅ Database created"

# Run Python initialization
echo "🐍 Running Python migrations..."
python -c "
from backend.database import init_db
from backend.models import Tenant, ApiKey
from backend.database import SessionLocal
import secrets

# Initialize tables
init_db()
print('✅ Tables created')

# Create demo tenant and API key
db = SessionLocal()

# Check if demo tenant exists
demo_tenant = db.query(Tenant).filter(Tenant.id == 'demo-tenant').first()

if not demo_tenant:
    # Create demo tenant
    demo_tenant = Tenant(
        id='demo-tenant',
        name='Demo Company',
        is_active=True,
        metadata={'tier': 'demo', 'created_by': 'init_script'}
    )
    db.add(demo_tenant)
    
    # Create API key
    api_key = ApiKey(
        key=ApiKey.generate_key('dbx_'),
        tenant_id='demo-tenant',
        name='Demo API Key',
        is_active=True
    )
    db.add(api_key)
    
    db.commit()
    
    print('')
    print('=' * 60)
    print('🎉 Demo tenant created!')
    print('=' * 60)
    print(f'Tenant ID: {demo_tenant.id}')
    print(f'API Key: {api_key.key}')
    print('=' * 60)
    print('')
    print('Save this API key! You will need it to make requests.')
    print('')
else:
    print('ℹ️  Demo tenant already exists')
    
    # Show existing API key
    api_key = db.query(ApiKey).filter(ApiKey.tenant_id == 'demo-tenant').first()
    if api_key:
        print(f'Existing API Key: {api_key.key}')

db.close()
"

echo "✅ Initialization complete!"
