-- AITI Automation - NocoDB Schema
-- Executar no NocoDB ou PostgreSQL

-- Tabela de Pedidos (vindos de email)
CREATE TABLE IF NOT EXISTS pedidos (
    id SERIAL PRIMARY KEY,
    cliente_nome VARCHAR(255),
    cliente_email VARCHAR(255),
    cliente_telefone VARCHAR(50),
    produtos JSONB,
    data_entrega DATE,
    notas TEXT,
    status VARCHAR(50) DEFAULT 'pendente',
    email_from VARCHAR(255),
    email_subject VARCHAR(500),
    email_date TIMESTAMP,
    confianca DECIMAL(3,2),
    erp_order_id VARCHAR(100),
    erp_synced_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para pedidos
CREATE INDEX idx_pedidos_status ON pedidos(status);
CREATE INDEX idx_pedidos_created ON pedidos(created_at);
CREATE INDEX idx_pedidos_cliente ON pedidos(cliente_email);

-- Tabela de Alertas de Stock
CREATE TABLE IF NOT EXISTS alertas_stock (
    id SERIAL PRIMARY KEY,
    data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    total INTEGER,
    rupturas INTEGER,
    criticos INTEGER,
    baixos INTEGER,
    relatorio TEXT,
    enviado_email BOOLEAN DEFAULT FALSE,
    enviado_telegram BOOLEAN DEFAULT FALSE
);

-- Tabela de Relatórios Diários
CREATE TABLE IF NOT EXISTS relatorios_diarios (
    id SERIAL PRIMARY KEY,
    data DATE UNIQUE,
    total_vendas DECIMAL(12,2),
    total_iva DECIMAL(12,2),
    total_bruto DECIMAL(12,2),
    num_faturas INTEGER,
    num_clientes INTEGER,
    top_produtos JSONB,
    resumo_ia TEXT,
    relatorio TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índice para relatórios
CREATE INDEX idx_relatorios_data ON relatorios_diarios(data);

-- Tabela de Produtos (cache local do ERP)
CREATE TABLE IF NOT EXISTS produtos_cache (
    product_id INTEGER PRIMARY KEY,
    name VARCHAR(255),
    reference VARCHAR(100),
    unit VARCHAR(20),
    price DECIMAL(10,2),
    stock DECIMAL(10,2),
    has_stock BOOLEAN DEFAULT TRUE,
    category_id INTEGER,
    synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Clientes (cache local do ERP)
CREATE TABLE IF NOT EXISTS clientes_cache (
    customer_id INTEGER PRIMARY KEY,
    name VARCHAR(255),
    email VARCHAR(255),
    vat VARCHAR(20),
    phone VARCHAR(50),
    address TEXT,
    city VARCHAR(100),
    zip_code VARCHAR(20),
    synced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índices para cache
CREATE INDEX idx_clientes_email ON clientes_cache(email);
CREATE INDEX idx_clientes_vat ON clientes_cache(vat);
CREATE INDEX idx_produtos_ref ON produtos_cache(reference);

-- Tabela de Log de Execuções
CREATE TABLE IF NOT EXISTS workflow_logs (
    id SERIAL PRIMARY KEY,
    workflow_name VARCHAR(100),
    execution_id VARCHAR(100),
    status VARCHAR(20),
    input_data JSONB,
    output_data JSONB,
    error_message TEXT,
    duration_ms INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Índice para logs
CREATE INDEX idx_logs_workflow ON workflow_logs(workflow_name, created_at);
