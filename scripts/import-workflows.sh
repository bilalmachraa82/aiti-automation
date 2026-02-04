#!/bin/bash
# AITI Automation - Import Workflows
# Importa workflows para n8n via API

set -e

N8N_URL="${N8N_URL:-http://localhost:5678}"
N8N_USER="${N8N_USER:-admin}"
N8N_PASSWORD="${N8N_PASSWORD:-}"

if [ -z "$N8N_PASSWORD" ]; then
    source .env 2>/dev/null || true
fi

if [ -z "$N8N_PASSWORD" ]; then
    echo "❌ N8N_PASSWORD não configurado"
    exit 1
fi

echo "📥 A importar workflows para n8n..."
echo "   URL: $N8N_URL"
echo ""

# Obter API key ou usar basic auth
AUTH_HEADER="Authorization: Basic $(echo -n "$N8N_USER:$N8N_PASSWORD" | base64)"

for workflow in workflows/*.json; do
    if [ -f "$workflow" ]; then
        name=$(basename "$workflow" .json)
        echo "   📄 $name..."
        
        response=$(curl -s -X POST "$N8N_URL/api/v1/workflows" \
            -H "$AUTH_HEADER" \
            -H "Content-Type: application/json" \
            -d @"$workflow" 2>&1)
        
        if echo "$response" | grep -q '"id"'; then
            echo "      ✅ Importado"
        else
            echo "      ⚠️  Pode já existir ou erro: $(echo "$response" | head -c 100)"
        fi
    fi
done

echo ""
echo "✅ Importação concluída!"
echo "   Aceda a $N8N_URL para verificar e activar os workflows."
