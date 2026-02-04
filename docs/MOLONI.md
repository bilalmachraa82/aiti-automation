# Integração Moloni

## Sobre o Moloni

O [Moloni](https://moloni.pt) é um ERP/facturação português muito usado por PMEs.
A AITI Automation integra nativamente com a API REST do Moloni.

## Configuração

### 1. Obter Credenciais API

1. Aceder a https://moloni.pt (login)
2. Definições → Programadores → API
3. Criar nova aplicação
4. Anotar:
   - Client ID
   - Client Secret
   - Company ID (ID da empresa)

### 2. Configurar no .env

```bash
MOLONI_CLIENT_ID=seu_client_id
MOLONI_CLIENT_SECRET=seu_client_secret
MOLONI_COMPANY_ID=123456

# Opção 1: Access/Refresh Tokens (recomendado)
MOLONI_ACCESS_TOKEN=token_aqui
MOLONI_REFRESH_TOKEN=refresh_aqui

# Opção 2: Username/Password (fallback)
MOLONI_USERNAME=email@empresa.pt
MOLONI_PASSWORD=password
```

### 3. Obter Tokens Iniciais

Se não tiver tokens, use o script:

```bash
# Via curl
curl "https://api.moloni.pt/v1/grant/?grant_type=password&client_id=SEU_CLIENT_ID&client_secret=SEU_SECRET&username=EMAIL&password=PASSWORD"

# Resposta:
{
  "access_token": "abc123...",
  "refresh_token": "xyz789...",
  "expires_in": 3600
}
```

Os tokens são automaticamente renovados pela integração.

---

## Uso nos Workflows

### HTTP Request Node (n8n)

**Exemplo: Obter Produtos**

```
URL: https://api.moloni.pt/v1/products/getAll/
Method: POST
Body (form-urlencoded):
  - access_token: {{$env.MOLONI_ACCESS_TOKEN}}
  - company_id: {{$env.MOLONI_COMPANY_ID}}
  - qty: 50
```

### Criar Encomenda

```
URL: https://api.moloni.pt/v1/customerOrders/insert/
Method: POST
Body:
  - access_token: {{$env.MOLONI_ACCESS_TOKEN}}
  - company_id: {{$env.MOLONI_COMPANY_ID}}
  - customer_id: 12345
  - date: 2026-02-04
  - products: [{"product_id": 111, "qty": 10, "price": 5.50}]
```

---

## Endpoints Úteis

### Clientes

| Endpoint | Descrição |
|----------|-----------|
| `customers/getAll` | Listar clientes |
| `customers/getOne` | Obter cliente por ID |
| `customers/getBySearch` | Pesquisar por nome/NIF |
| `customers/insert` | Criar cliente |
| `customers/update` | Actualizar cliente |

### Produtos

| Endpoint | Descrição |
|----------|-----------|
| `products/getAll` | Listar produtos |
| `products/getOne` | Obter produto por ID |
| `products/getBySearch` | Pesquisar por nome/ref |
| `products/getStock` | Ver stock de produto |

### Documentos

| Endpoint | Descrição |
|----------|-----------|
| `invoices/getAll` | Listar facturas |
| `invoices/insert` | Criar factura |
| `customerOrders/getAll` | Listar encomendas |
| `customerOrders/insert` | Criar encomenda |

### Outros

| Endpoint | Descrição |
|----------|-----------|
| `companies/getOne` | Info da empresa |
| `productCategories/getAll` | Categorias |
| `measurementUnits/getAll` | Unidades de medida |

---

## Exemplo Completo: Email → Encomenda

### Workflow Simplificado

```
1. 📧 Email chega com pedido
2. 🤖 Claude extrai: cliente, produtos, quantidades
3. 🔍 Pesquisar cliente no Moloni (por email ou nome)
4. 🔍 Mapear produtos para IDs do Moloni
5. 📤 Criar encomenda no Moloni
6. ✅ Enviar confirmação
```

### Código para Mapear Produtos

```javascript
// No n8n Code node
const pedido = $input.first().json;
const produtos_moloni = [];

// Lista de produtos do Moloni (obtida anteriormente)
const catalogo = $('Obter Produtos Moloni').first().json;

for (const item of pedido.produtos) {
  // Procurar produto por nome
  const match = catalogo.find(p => 
    p.name.toLowerCase().includes(item.nome.toLowerCase()) ||
    p.reference?.toLowerCase() === item.nome.toLowerCase()
  );
  
  if (match) {
    produtos_moloni.push({
      product_id: match.product_id,
      name: match.name,
      qty: item.quantidade,
      price: match.price
    });
  } else {
    // Produto não encontrado - marcar para revisão manual
    produtos_moloni.push({
      product_id: null,
      name: item.nome + " ⚠️ NÃO ENCONTRADO",
      qty: item.quantidade,
      price: 0
    });
  }
}

return [{ json: { ...pedido, produtos_moloni } }];
```

---

## Troubleshooting

### Token Expirado

Os access tokens expiram após 1 hora. Use refresh token:

```bash
curl "https://api.moloni.pt/v1/grant/?grant_type=refresh_token&client_id=ID&client_secret=SECRET&refresh_token=REFRESH"
```

### Erro 401

- Verificar se access_token está correcto
- Verificar se company_id corresponde ao token

### Erro "company not found"

- O company_id deve ser o ID numérico, não o nome
- Obter via `companies/getAll`

### Produtos não aparecem

- Verificar se produtos têm stock activo
- Alguns produtos podem estar arquivados

---

## Referência API Completa

Documentação oficial: https://www.moloni.pt/dev/

---

*Documento actualizado: Fevereiro 2026*
