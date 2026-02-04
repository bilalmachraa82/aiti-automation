#!/usr/bin/env python3
"""
AITI Automation - Moloni ERP Integration
Cliente Python para a API do Moloni

Uso:
    from integrations.moloni import MoloniClient
    
    client = MoloniClient()
    customers = client.get_customers()
    products = client.get_products()
"""

import os
import json
import requests
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from dataclasses import dataclass


@dataclass
class MoloniConfig:
    """Configuração do Moloni"""
    client_id: str
    client_secret: str
    company_id: str
    access_token: str = ""
    refresh_token: str = ""
    username: str = ""
    password: str = ""


class MoloniClient:
    """Cliente para a API REST do Moloni"""
    
    BASE_URL = "https://api.moloni.pt/v1"
    
    def __init__(self, config: Optional[MoloniConfig] = None):
        """
        Inicializa o cliente Moloni.
        
        Se config não for fornecido, tenta carregar das variáveis de ambiente.
        """
        if config:
            self.config = config
        else:
            self.config = MoloniConfig(
                client_id=os.getenv("MOLONI_CLIENT_ID", ""),
                client_secret=os.getenv("MOLONI_CLIENT_SECRET", ""),
                company_id=os.getenv("MOLONI_COMPANY_ID", ""),
                access_token=os.getenv("MOLONI_ACCESS_TOKEN", ""),
                refresh_token=os.getenv("MOLONI_REFRESH_TOKEN", ""),
                username=os.getenv("MOLONI_USERNAME", ""),
                password=os.getenv("MOLONI_PASSWORD", "")
            )
        
        self.token_expires: Optional[datetime] = None
        self._validate_config()
    
    def _validate_config(self):
        """Valida que temos credenciais mínimas"""
        if not self.config.client_id or not self.config.client_secret:
            raise ValueError("MOLONI_CLIENT_ID e MOLONI_CLIENT_SECRET são obrigatórios")
        if not self.config.company_id:
            raise ValueError("MOLONI_COMPANY_ID é obrigatório")
    
    # ==========================================
    # Autenticação
    # ==========================================
    
    def refresh_access_token(self) -> bool:
        """
        Renova o access token usando refresh token.
        Se falhar, tenta password grant como fallback.
        """
        if self.config.refresh_token:
            if self._try_refresh_token():
                return True
        
        if self.config.username and self.config.password:
            return self._try_password_grant()
        
        return False
    
    def _try_refresh_token(self) -> bool:
        """Tenta renovar token via refresh_token grant"""
        params = {
            "grant_type": "refresh_token",
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "refresh_token": self.config.refresh_token
        }
        
        response = requests.get(f"{self.BASE_URL}/grant/", params=params)
        
        if response.status_code == 200:
            data = response.json()
            self.config.access_token = data.get("access_token", "")
            self.config.refresh_token = data.get("refresh_token", "")
            self.token_expires = datetime.now() + timedelta(seconds=data.get("expires_in", 3600))
            return True
        
        return False
    
    def _try_password_grant(self) -> bool:
        """Tenta obter token via password grant"""
        params = {
            "grant_type": "password",
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "username": self.config.username,
            "password": self.config.password
        }
        
        response = requests.get(f"{self.BASE_URL}/grant/", params=params)
        
        if response.status_code == 200:
            data = response.json()
            self.config.access_token = data.get("access_token", "")
            self.config.refresh_token = data.get("refresh_token", "")
            self.token_expires = datetime.now() + timedelta(seconds=data.get("expires_in", 3600))
            return True
        
        return False
    
    def _ensure_token(self):
        """Garante que temos um token válido"""
        if not self.config.access_token:
            if not self.refresh_access_token():
                raise Exception("Não foi possível obter access token do Moloni")
        
        if self.token_expires and datetime.now() >= self.token_expires:
            if not self.refresh_access_token():
                raise Exception("Não foi possível renovar access token do Moloni")
    
    # ==========================================
    # Requests
    # ==========================================
    
    def _request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[Any]:
        """
        Faz um request POST à API do Moloni.
        
        A API do Moloni usa POST para tudo, com dados em form-urlencoded.
        """
        self._ensure_token()
        
        url = f"{self.BASE_URL}/{endpoint}/"
        query_params = {"access_token": self.config.access_token}
        
        body = {"company_id": self.config.company_id}
        if params:
            body.update(params)
        
        response = requests.post(url, params=query_params, data=body)
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"❌ Erro Moloni [{endpoint}]: {response.status_code} - {response.text}")
            return None
    
    def _get_all_paginated(self, endpoint: str, params: Optional[Dict] = None, batch_size: int = 50) -> List[Dict]:
        """Obtém todos os registos com paginação automática"""
        all_records = []
        offset = 0
        
        while True:
            request_params = {"qty": batch_size, "offset": offset}
            if params:
                request_params.update(params)
            
            batch = self._request(endpoint, request_params) or []
            
            if not batch:
                break
            
            all_records.extend(batch)
            
            if len(batch) < batch_size:
                break
            
            offset += batch_size
        
        return all_records
    
    # ==========================================
    # Clientes
    # ==========================================
    
    def get_customers(self, qty: int = 50, offset: int = 0) -> List[Dict]:
        """Obtém lista de clientes"""
        return self._request("customers/getAll", {"qty": qty, "offset": offset}) or []
    
    def get_all_customers(self) -> List[Dict]:
        """Obtém todos os clientes (paginação automática)"""
        return self._get_all_paginated("customers/getAll")
    
    def get_customer(self, customer_id: int) -> Optional[Dict]:
        """Obtém um cliente específico"""
        return self._request("customers/getOne", {"customer_id": customer_id})
    
    def search_customer(self, search: str) -> List[Dict]:
        """Pesquisa clientes por nome ou NIF"""
        return self._request("customers/getBySearch", {"search": search}) or []
    
    def create_customer(self, data: Dict) -> Optional[Dict]:
        """Cria um novo cliente"""
        return self._request("customers/insert", data)
    
    def update_customer(self, customer_id: int, data: Dict) -> Optional[Dict]:
        """Atualiza um cliente"""
        data["customer_id"] = customer_id
        return self._request("customers/update", data)
    
    # ==========================================
    # Produtos
    # ==========================================
    
    def get_products(self, qty: int = 50, offset: int = 0) -> List[Dict]:
        """Obtém lista de produtos"""
        return self._request("products/getAll", {"qty": qty, "offset": offset}) or []
    
    def get_all_products(self) -> List[Dict]:
        """Obtém todos os produtos (paginação automática)"""
        return self._get_all_paginated("products/getAll")
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        """Obtém um produto específico"""
        return self._request("products/getOne", {"product_id": product_id})
    
    def search_product(self, search: str) -> List[Dict]:
        """Pesquisa produtos por nome ou referência"""
        return self._request("products/getBySearch", {"search": search}) or []
    
    def get_product_stock(self, product_id: int) -> Optional[Dict]:
        """Obtém stock de um produto"""
        return self._request("products/getStock", {"product_id": product_id})
    
    # ==========================================
    # Documentos (Faturas, Encomendas, etc.)
    # ==========================================
    
    def get_invoices(self, year: int, qty: int = 50, offset: int = 0) -> List[Dict]:
        """Obtém faturas de um ano"""
        return self._request("invoices/getAll", {"year": year, "qty": qty, "offset": offset}) or []
    
    def get_all_invoices(self, year: int) -> List[Dict]:
        """Obtém todas as faturas de um ano"""
        return self._get_all_paginated("invoices/getAll", {"year": year})
    
    def create_invoice(self, data: Dict) -> Optional[Dict]:
        """Cria uma fatura"""
        return self._request("invoices/insert", data)
    
    def get_customer_orders(self, year: int, qty: int = 50, offset: int = 0) -> List[Dict]:
        """Obtém encomendas de cliente"""
        return self._request("customerOrders/getAll", {"year": year, "qty": qty, "offset": offset}) or []
    
    def create_customer_order(self, data: Dict) -> Optional[Dict]:
        """
        Cria uma encomenda de cliente.
        
        Exemplo de data:
        {
            "customer_id": 12345,
            "date": "2026-02-04",
            "expiration_date": "2026-02-11",
            "our_reference": "PED-001",
            "your_reference": "Email 04/02",
            "products": [
                {
                    "product_id": 111,
                    "qty": 10,
                    "price": 5.50
                }
            ]
        }
        """
        return self._request("customerOrders/insert", data)
    
    # ==========================================
    # Categorias e Unidades
    # ==========================================
    
    def get_product_categories(self) -> List[Dict]:
        """Obtém categorias de produtos"""
        return self._request("productCategories/getAll") or []
    
    def get_measurement_units(self) -> List[Dict]:
        """Obtém unidades de medida"""
        return self._request("measurementUnits/getAll") or []
    
    # ==========================================
    # Utilitários
    # ==========================================
    
    def test_connection(self) -> bool:
        """Testa a conexão com o Moloni"""
        try:
            self._ensure_token()
            result = self._request("companies/getOne")
            return result is not None
        except Exception as e:
            print(f"❌ Erro de conexão: {e}")
            return False
    
    def get_company_info(self) -> Optional[Dict]:
        """Obtém informação da empresa"""
        return self._request("companies/getOne")


# ==========================================
# Funções de Conveniência para n8n
# ==========================================

def normalize_product_name(name: str, products: List[Dict]) -> Optional[Dict]:
    """
    Tenta encontrar um produto pelo nome (fuzzy match).
    Útil para mapear nomes de emails para códigos do ERP.
    """
    name_lower = name.lower().strip()
    
    # Match exacto primeiro
    for p in products:
        if p.get("name", "").lower() == name_lower:
            return p
        if p.get("reference", "").lower() == name_lower:
            return p
    
    # Match parcial
    for p in products:
        if name_lower in p.get("name", "").lower():
            return p
    
    return None


def format_order_for_moloni(
    customer_id: int,
    products: List[Dict],
    delivery_date: Optional[str] = None,
    reference: Optional[str] = None
) -> Dict:
    """
    Formata dados de um pedido para criar no Moloni.
    
    products deve ser lista com:
    [{"product_id": 123, "qty": 10, "price": 5.50}, ...]
    """
    today = datetime.now().strftime("%Y-%m-%d")
    
    return {
        "customer_id": customer_id,
        "date": today,
        "expiration_date": delivery_date or today,
        "our_reference": reference or f"AUTO-{datetime.now().strftime('%Y%m%d%H%M')}",
        "products": products
    }


if __name__ == "__main__":
    # Teste de conexão
    print("🔌 A testar conexão com Moloni...")
    
    client = MoloniClient()
    
    if client.test_connection():
        print("✅ Conexão OK!")
        
        info = client.get_company_info()
        if info:
            print(f"   Empresa: {info.get('name')}")
        
        customers = client.get_customers(qty=5)
        print(f"   Clientes: {len(customers)} (primeiros 5)")
        
        products = client.get_products(qty=5)
        print(f"   Produtos: {len(products)} (primeiros 5)")
    else:
        print("❌ Falha na conexão")
