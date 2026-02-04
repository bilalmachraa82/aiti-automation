<![CDATA[# 🤖 AITI Automation

**Automação de processos empresariais com n8n + IA para PMEs portuguesas**

![n8n](https://img.shields.io/badge/n8n-Automation-orange)
![Claude](https://img.shields.io/badge/Claude-AI-purple)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
![Moloni](https://img.shields.io/badge/Moloni-Integrado-green)

---

## 🎯 O Que É

AITI Automation é uma solução **pronta a usar** que automatiza tarefas repetitivas nas empresas:

- 📧 **Processar emails de pedidos** → criar encomendas no ERP
- 📦 **Monitorizar stock** → alertas automáticos
- 📊 **Relatórios diários** → enviados por email/Telegram
- 🤖 **IA incluída** → extracção inteligente de dados

---

## 💰 ROI Esperado

| Cenário | Antes | Depois | Poupança |
|---------|-------|--------|----------|
| 100 pedidos/dia × 8 min | 13h/dia | 3h/dia | **-10h/dia** |
| 12% erros manuais | €500/mês | €100/mês | **-80%** |
| Relatórios manuais | 2h/dia | 0 | **Automático** |

**ROI típico: 350-500% no primeiro ano**

---

## 🚀 Quick Start

### 1. Requisitos

- Docker & Docker Compose
- API Key da Anthropic (Claude) ou OpenAI
- (Opcional) Credenciais Moloni

### 2. Instalação

```bash
# Clonar repositório
git clone https://github.com/bilalmachraa82/aiti-automation.git
cd aiti-automation

# Configurar
cp .env.example .env
nano .env  # Preencher credenciais

# Iniciar
docker-compose up -d

# Verificar
docker-compose ps
```

### 3. Aceder

- **n8n:** http://localhost:5678 (user: admin)
- **NocoDB:** http://localhost:8080

### 4. Importar Workflows

1. Abrir n8n → Settings → Import
2. Importar os ficheiros de `workflows/`:
   - `01-email-to-erp.json`
   - `02-alertas-stock.json`
   - `03-relatorio-diario.json`

---

## 📦 Workflows Incluídos

### 📧 1. Email → ERP

Processa emails de pedidos automaticamente:

```
📧 Email chega → 🤖 Claude extrai dados → 💾 Guarda → 📤 Cria no ERP → ✅ Confirma
```

**Funcionalidades:**
- Monitoriza caixa de email (IMAP)
- IA extrai cliente, produtos, quantidades
- Guarda no NocoDB para validação
- (Opcional) Cria encomenda no Moloni
- (Opcional) Envia confirmação

### 📦 2. Alertas de Stock

Monitoriza stock e envia alertas:

```
⏰ A cada 6h → 📥 Lê stock → 🔍 Filtra críticos → 📱 Alerta
```

**Níveis:**
- 🔴 **Ruptura:** Stock = 0
- 🟠 **Crítico:** Stock ≤ 10
- 🟡 **Baixo:** Stock ≤ 25

### 📊 3. Relatório Diário

Gera resumo de vendas com análise IA:

```
⏰ 18:00 → 📥 Faturas do dia → 📊 Processa → 🤖 Análise IA → 📧 Envia
```

**Inclui:**
- Total de vendas e IVA
- Número de faturas e clientes
- Top 5 produtos
- Análise e sugestões por IA

---

## 🔧 Configuração

### Variáveis de Ambiente

```bash
# n8n
N8N_USER=admin
N8N_PASSWORD=sua-password-segura

# IA (escolher um)
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...

# Moloni (opcional)
MOLONI_CLIENT_ID=
MOLONI_CLIENT_SECRET=
MOLONI_ACCESS_TOKEN=
MOLONI_COMPANY_ID=

# Alertas
ALERT_EMAIL=gestor@empresa.pt
TELEGRAM_BOT_TOKEN=
TELEGRAM_CHAT_ID=
```

### Configurar Email (IMAP)

No n8n, criar credencial IMAP:
- **Host:** imap.gmail.com (ou outro)
- **Port:** 993
- **User:** seu-email
- **Password:** app password (não a password normal!)

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────┐
│                   Docker Host                    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐      │
│  │   n8n    │  │ NocoDB   │  │  Redis   │      │
│  │  :5678   │  │  :8080   │  │  :6379   │      │
│  └────┬─────┘  └────┬─────┘  └──────────┘      │
│       │             │                           │
│       └──────┬──────┘                           │
│              │                                  │
│      ┌───────▼───────┐                         │
│      │   Workflows   │                         │
│      └───────────────┘                         │
└─────────────────────────────────────────────────┘
           │              │              │
    ┌──────▼──────┐ ┌─────▼─────┐ ┌─────▼─────┐
    │   Claude    │ │   Email   │ │   Moloni  │
    │   (IA)      │ │   IMAP    │ │   API     │
    └─────────────┘ └───────────┘ └───────────┘
```

---

## 📚 Documentação

- [Guia de Setup Detalhado](docs/SETUP.md)
- [Integração Moloni](docs/MOLONI.md)
- [Customização de Workflows](docs/CUSTOMIZATION.md)
- [FAQ](docs/FAQ.md)

---

## 🤝 Suporte

**AITI - Tecnologia e Inovação**

- 📧 Email: info@aiparati.pt
- 📱 Telefone: +351 XXX XXX XXX
- 🌐 Website: https://aiparati.pt

### Serviços

| Serviço | Preço |
|---------|-------|
| Setup básico (3 workflows) | €4.000 |
| Setup avançado (custom) | €6.000 - €8.000 |
| Suporte mensal | €200 - €500 |
| Formação (4h) | €500 |

---

## 📄 Licença

MIT License - Uso livre para fins comerciais.

---

## 🙏 Créditos

- [n8n](https://n8n.io) - Motor de automação
- [NocoDB](https://nocodb.com) - Base de dados visual
- [Anthropic Claude](https://anthropic.com) - IA
- [Moloni](https://moloni.pt) - ERP português

---

*Desenvolvido por [AiParaTi](https://aiparati.pt) 🇵🇹*
]]>