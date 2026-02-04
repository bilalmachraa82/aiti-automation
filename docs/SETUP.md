# Guia de Setup Detalhado

## Pré-requisitos

### 1. Docker

Instalar Docker e Docker Compose:

**Ubuntu/Debian:**
```bash
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER
# Logout e login novamente
```

**macOS:**
```bash
brew install --cask docker
# Abrir Docker Desktop
```

### 2. API Keys

#### Anthropic (Claude) - Recomendado

1. Criar conta em https://console.anthropic.com
2. Gerar API key
3. Adicionar ao `.env`: `ANTHROPIC_API_KEY=sk-ant-...`

#### OpenAI (alternativa)

1. Criar conta em https://platform.openai.com
2. Gerar API key
3. Adicionar ao `.env`: `OPENAI_API_KEY=sk-...`

---

## Instalação

### 1. Clonar Repositório

```bash
git clone https://github.com/bilalmachraa82/aiti-automation.git
cd aiti-automation
```

### 2. Configurar Ambiente

```bash
cp .env.example .env
nano .env  # ou code .env
```

**Campos obrigatórios:**
- `N8N_PASSWORD` - Password segura para n8n
- `ANTHROPIC_API_KEY` ou `OPENAI_API_KEY` - API de IA

### 3. Iniciar Serviços

```bash
# Modo interactivo (para debug)
docker-compose up

# Modo background (produção)
docker-compose up -d
```

### 4. Verificar

```bash
# Ver estado
docker-compose ps

# Ver logs
docker-compose logs -f n8n
docker-compose logs -f nocodb
```

---

## Configuração n8n

### 1. Primeiro Acesso

1. Abrir http://localhost:5678
2. Login com user/password do `.env`
3. Completar setup inicial

### 2. Criar Credenciais

**Menu:** Settings → Credentials → Add Credential

#### Anthropic API
- Name: `Anthropic API`
- API Key: (colar do .env)

#### Email IMAP (para monitorização)
- Name: `IMAP Pedidos`
- Host: `imap.gmail.com` (ou outro)
- Port: `993`
- User: `pedidos@suaempresa.pt`
- Password: App Password (não a password normal!)

**Gmail:** Criar App Password em https://myaccount.google.com/apppasswords

#### NocoDB API
- Name: `NocoDB API`
- API Token: (obter em NocoDB → Settings → API Tokens)

### 3. Importar Workflows

1. Menu → Import from File
2. Seleccionar `workflows/01-email-to-erp.json`
3. Repetir para outros workflows
4. **Importante:** Associar as credenciais criadas aos nós

---

## Configuração NocoDB

### 1. Primeiro Acesso

1. Abrir http://localhost:8080
2. Criar conta admin
3. Criar base de dados `AITI`

### 2. Criar Tabelas

#### Tabela: `pedidos`

| Campo | Tipo | Notas |
|-------|------|-------|
| id | Auto Number | PK |
| cliente_nome | Single Line Text | |
| cliente_email | Email | |
| produtos | Long Text | JSON |
| data_entrega | Date | |
| notas | Long Text | |
| status | Single Select | pendente/processado/erro |
| email_from | Single Line Text | |
| email_subject | Single Line Text | |
| confianca | Decimal | 0-1 |
| created_at | Created Time | |

#### Tabela: `alertas_stock`

| Campo | Tipo |
|-------|------|
| id | Auto Number |
| data | DateTime |
| total | Number |
| rupturas | Number |
| criticos | Number |
| baixos | Number |
| relatorio | Long Text |

#### Tabela: `relatorios_diarios`

| Campo | Tipo |
|-------|------|
| id | Auto Number |
| data | Date |
| total_vendas | Decimal |
| total_iva | Decimal |
| num_faturas | Number |
| num_clientes | Number |
| resumo_ia | Long Text |
| relatorio | Long Text |

### 3. Obter API Token

1. Settings → API Tokens
2. Create Token
3. Copiar e adicionar às credenciais do n8n

---

## Produção

### SSL com Traefik (Opcional)

Para HTTPS em produção, adicionar Traefik ao `docker-compose.yml`:

```yaml
services:
  traefik:
    image: traefik:v2.10
    command:
      - "--api.insecure=true"
      - "--providers.docker=true"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.le.acme.email=seu@email.pt"
      - "--certificatesresolvers.le.acme.storage=/letsencrypt/acme.json"
      - "--certificatesresolvers.le.acme.httpchallenge.entrypoint=web"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock:ro
      - traefik_certs:/letsencrypt
    networks:
      - aiti-network

  n8n:
    # ... config existente ...
    labels:
      - "traefik.enable=true"
      - "traefik.http.routers.n8n.rule=Host(`n8n.seudominio.pt`)"
      - "traefik.http.routers.n8n.tls.certresolver=le"
```

### Backups

```bash
# Backup volumes
docker run --rm -v aiti_n8n_data:/data -v $(pwd):/backup alpine tar czf /backup/n8n-backup.tar.gz -C /data .
docker run --rm -v aiti_nocodb_data:/data -v $(pwd):/backup alpine tar czf /backup/nocodb-backup.tar.gz -C /data .

# Restore
docker run --rm -v aiti_n8n_data:/data -v $(pwd):/backup alpine tar xzf /backup/n8n-backup.tar.gz -C /data
```

### Monitorização

Adicionar healthchecks já incluídos no docker-compose:

```bash
# Ver saúde dos containers
docker-compose ps

# Reiniciar se necessário
docker-compose restart n8n
```

---

## Troubleshooting

### n8n não arranca

```bash
docker-compose logs n8n
# Verificar se porta 5678 está livre
lsof -i :5678
```

### NocoDB não guarda dados

```bash
# Verificar permissões do volume
docker-compose exec nocodb ls -la /data
```

### Workflows não correm

1. Verificar se workflow está activo (toggle verde)
2. Verificar credenciais associadas
3. Ver execução em Executions

### Email IMAP não funciona

1. Gmail: usar App Password, não password normal
2. Verificar se IMAP está activo nas settings do email
3. Testar credenciais manualmente

---

*Documento actualizado: Fevereiro 2026*
