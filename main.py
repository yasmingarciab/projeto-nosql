"""
Atividade: Conexão Python com NoSQL (MongoDB e Redis)
Script principal com operações de CRUD no MongoDB e Redis,
incluindo caso de uso integrado de cache.
"""

import os
import json
import time
from datetime import datetime

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
import redis
from redis.exceptions import ConnectionError as RedisConnectionError, AuthenticationError


# ─────────────────────────────────────────────
# CONFIGURAÇÕES DE CONEXÃO (via variáveis de ambiente)
# ─────────────────────────────────────────────

MONGO_URI = os.getenv("MONGO_URI", "mongodb+srv://admin:yasmingarbor@cluster.thq6mte.mongodb.net/desafio_nosql?appName=Cluster")
REDIS_HOST = os.getenv("REDIS_HOST", "euphoric-sapphire-friends-75865.db.redis.io")
REDIS_PORT = int(os.getenv("REDIS_PORT", "10214"))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "OvfjRyacoO9IXESnr6fqIIoy2ioctlIe")

CACHE_TTL = 60  # segundos


# ─────────────────────────────────────────────
# CONEXÕES
# ─────────────────────────────────────────────

def conectar_mongodb() -> MongoClient:
    """Conecta ao MongoDB Atlas e retorna o client."""
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        print("✅ Conectado ao MongoDB Atlas com sucesso.")
        return client
    except ConnectionFailure as e:
        print(f"❌ Falha de conexão com MongoDB: {e}")
        raise
    except OperationFailure as e:
        print(f"❌ Falha de autenticação no MongoDB: {e}")
        raise


def conectar_redis() -> redis.Redis:
    """Conecta ao Redis Cloud e retorna o client."""
    try:
        r = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            decode_responses=True,
            socket_connect_timeout=5,
        )
        r.ping()
        print("✅ Conectado ao Redis com sucesso.")
        return r
    except RedisConnectionError as e:
        print(f"❌ Falha de conexão com Redis: {e}")
        raise
    except AuthenticationError as e:
        print(f"❌ Falha de autenticação no Redis: {e}")
        raise


# ─────────────────────────────────────────────
# OPERAÇÕES MONGODB
# ─────────────────────────────────────────────

def inserir_produtos(colecao) -> None:
    """Insere pelo menos 3 produtos na coleção."""
    produtos = [
        {"nome": "Café Especial", "preco": 35.90, "categoria": "bebidas"},
        {"nome": "Notebook Gamer", "preco": 4500.00, "categoria": "eletronicos"},
        {"nome": "Caneta Esferográfica", "preco": 2.50, "categoria": "papelaria"},
        {"nome": "Headset Bluetooth", "preco": 199.99, "categoria": "eletronicos"},
        {"nome": "Água Mineral 500ml", "preco": 3.00, "categoria": "bebidas"},
    ]

    # Evita duplicatas: remove antes de inserir
    colecao.delete_many({})
    resultado = colecao.insert_many(produtos)
    print(f"\n📦 {len(resultado.inserted_ids)} produtos inseridos no MongoDB.")


def consultar_produtos_caros(colecao, preco_minimo: float = 10.0) -> list:
    """Retorna produtos com preço acima do valor informado."""
    produtos = list(colecao.find({"preco": {"$gt": preco_minimo}}, {"_id": 0}))
    print(f"\n🔍 Produtos com preço > R${preco_minimo:.2f}:")
    for p in produtos:
        print(f"   - {p['nome']}: R${p['preco']:.2f} [{p['categoria']}]")
    return produtos


def atualizar_preco_produto(colecao, nome: str, novo_preco: float) -> None:
    """Atualiza o preço de um produto pelo nome."""
    resultado = colecao.update_one(
        {"nome": nome},
        {"$set": {"preco": novo_preco}}
    )
    if resultado.modified_count > 0:
        print(f"\n✏️  Preço de '{nome}' atualizado para R${novo_preco:.2f}.")
    else:
        print(f"\n⚠️  Produto '{nome}' não encontrado para atualização.")


def remover_produto_por_categoria(colecao, categoria: str) -> None:
    """Remove todos os produtos de uma categoria."""
    resultado = colecao.delete_many({"categoria": categoria})
    print(f"\n🗑️  {resultado.deleted_count} produto(s) da categoria '{categoria}' removido(s).")


# ─────────────────────────────────────────────
# OPERAÇÕES REDIS
# ─────────────────────────────────────────────

def operacoes_redis(r: redis.Redis) -> None:
    """Demonstra operações básicas no Redis."""

    # String de boas-vindas
    r.set("mensagem:inicio", "Bem-vindo ao sistema de produtos NoSQL! 🎉")
    msg = r.get("mensagem:inicio")
    print(f"\n💬 Mensagem de boas-vindas: {msg}")

    # Hash com dados de usuário
    r.hset("usuario:1", mapping={
        "nome": "Maria Silva",
        "email": "maria@exemplo.com",
        "perfil": "admin"
    })
    usuario = r.hgetall("usuario:1")
    print(f"\n👤 Usuário no Redis: {usuario}")

    # Lista de logs de acesso
    chave_logs = "logs:acesso"
    r.delete(chave_logs)  # limpa logs anteriores

    acoes = ["login", "listou produtos", "atualizou preço", "logout"]
    for acao in acoes:
        log_entry = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "acao": acao
        })
        r.rpush(chave_logs, log_entry)

    # Recupera e exibe todos os logs
    logs = r.lrange(chave_logs, 0, -1)
    print(f"\n📋 Logs de acesso ({len(logs)} registros):")
    for log in logs:
        entry = json.loads(log)
        print(f"   [{entry['timestamp']}] → {entry['acao']}")


# ─────────────────────────────────────────────
# CASO INTEGRADO: CACHE com Redis
# ─────────────────────────────────────────────

def buscar_produto_com_cache(nome: str, colecao, r: redis.Redis) -> dict | None:
    """
    Busca um produto por nome.
    - Verifica primeiro no cache Redis.
    - Se não existir, busca no MongoDB, armazena no Redis (TTL 60s) e retorna.
    """
    chave_cache = f"produto:{nome.lower().replace(' ', '_')}"

    # Tenta o cache
    dados_cache = r.get(chave_cache)
    if dados_cache:
        print(f"\n⚡ Cache HIT para '{nome}' (Redis) — TTL restante: {r.ttl(chave_cache)}s")
        return json.loads(dados_cache)

    # Cache miss → busca no MongoDB
    print(f"\n🔄 Cache MISS para '{nome}' — buscando no MongoDB...")
    produto = colecao.find_one({"nome": nome}, {"_id": 0})

    if produto:
        r.setex(chave_cache, CACHE_TTL, json.dumps(produto))
        print(f"   ✅ Produto encontrado e armazenado no cache por {CACHE_TTL}s.")
        return produto

    print(f"   ⚠️  Produto '{nome}' não encontrado no MongoDB.")
    return None


# ─────────────────────────────────────────────
# EXECUÇÃO PRINCIPAL
# ─────────────────────────────────────────────

def main():
    print("=" * 55)
    print("   Atividade NoSQL — MongoDB + Redis com Python")
    print("=" * 55)

    # Conexões
    mongo_client = conectar_mongodb()
    r = conectar_redis()

    db = mongo_client["desafio_nosql"]
    colecao = db["produtos"]

    # ── MongoDB ──────────────────────────────
    print("\n" + "─" * 40)
    print("  MONGODB — Operações CRUD")
    print("─" * 40)

    inserir_produtos(colecao)
    consultar_produtos_caros(colecao, preco_minimo=10.0)
    atualizar_preco_produto(colecao, "Café Especial", 39.90)
    remover_produto_por_categoria(colecao, "papelaria")

    # ── Redis ────────────────────────────────
    print("\n" + "─" * 40)
    print("  REDIS — Operações Básicas")
    print("─" * 40)

    operacoes_redis(r)

    # ── Cache Integrado ──────────────────────
    print("\n" + "─" * 40)
    print("  CACHE INTEGRADO — Redis + MongoDB")
    print("─" * 40)

    produto = buscar_produto_com_cache("Notebook Gamer", colecao, r)
    if produto:
        print(f"   Dados retornados: {produto}")

    print("\n   Segunda chamada (deve vir do cache):")
    produto = buscar_produto_com_cache("Notebook Gamer", colecao, r)
    if produto:
        print(f"   Dados retornados: {produto}")

    # Encerra conexões
    mongo_client.close()
    r.close()

    print("\n" + "=" * 55)
    print("   Execução concluída com sucesso! ✅")
    print("=" * 55)


if __name__ == "__main__":
    main()
