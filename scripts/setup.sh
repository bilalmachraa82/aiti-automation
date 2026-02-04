#!/bin/bash
# AITI Automation - Setup Script
# Configura o ambiente de desenvolvimento/produção

set -e

echo "🚀 AITI Automation - Setup"
echo "=========================="
echo ""

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Instale em: https://docker.com"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose não encontrado."
    exit 1
fi

echo "✅ Docker encontrado"

# Verificar se .env existe
if [ ! -f .env ]; then
    echo ""
    echo "📝 A criar ficheiro .env..."
    cp .env.example .env
    echo "   Edite .env com as suas credenciais antes de continuar."
    echo "   Exemplo: nano .env"
    echo ""
    read -p "Pressione ENTER quando .env estiver configurado..."
fi

# Validar .env tem os campos obrigatórios
source .env 2>/dev/null || true

if [ -z "$N8N_PASSWORD" ] || [ "$N8N_PASSWORD" == "changeme" ]; then
    echo "⚠️  N8N_PASSWORD não configurado ou inseguro!"
    read -p "Introduza password para n8n: " N8N_PASSWORD
    sed -i "s/N8N_PASSWORD=.*/N8N_PASSWORD=$N8N_PASSWORD/" .env
fi

if [ -z "$ANTHROPIC_API_KEY" ] && [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  Nenhuma API key de IA configurada."
    echo "   Configure ANTHROPIC_API_KEY ou OPENAI_API_KEY no .env"
fi

echo ""
echo "🐳 A iniciar containers..."
docker compose up -d

echo ""
echo "⏳ A aguardar que os serviços iniciem..."
sleep 10

# Verificar se estão a correr
if docker compose ps | grep -q "Up"; then
    echo ""
    echo "✅ AITI Automation está a correr!"
    echo ""
    echo "📍 Acessos:"
    echo "   n8n:    http://localhost:${N8N_PORT:-5678}"
    echo "   NocoDB: http://localhost:${NOCODB_PORT:-8080}"
    echo ""
    echo "🔐 Credenciais n8n:"
    echo "   User: ${N8N_USER:-admin}"
    echo "   Pass: (ver .env)"
    echo ""
    echo "📚 Próximos passos:"
    echo "   1. Aceder a n8n e criar credenciais (Anthropic, IMAP, etc.)"
    echo "   2. Importar workflows de ./workflows/"
    echo "   3. Configurar NocoDB com as tabelas necessárias"
    echo "   4. Activar workflows"
    echo ""
else
    echo "❌ Erro ao iniciar containers. Verifique os logs:"
    echo "   docker compose logs"
fi
