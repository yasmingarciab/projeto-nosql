# 🗄️ Conexão Python com NoSQL — MongoDB e Redis

Projeto desenvolvido como atividade prática de integração Python com bancos NoSQL, demonstrando operações CRUD no **MongoDB Atlas** e **Redis Cloud**, além de um caso de uso de **cache integrado** entre os dois bancos.

---

## 📋 Funcionalidades

| Banco | Operação |
|---|---|
| MongoDB | Inserção de múltiplos documentos |
| MongoDB | Consulta com filtro de preço (`$gt`) |
| MongoDB | Atualização de campo (`$set`) |
| MongoDB | Remoção por categoria |
| Redis | Armazenamento de string (boas-vindas) |
| Redis | Hash com dados de usuário |
| Redis | Lista de logs de acesso |
| Integrado | Cache de produto com TTL de 60s |

---

## 📁 Estrutura do Projeto

```
projeto_nosql/
├── main.py           # Script principal com todas as operações
├── requirements.txt  # Dependências Python
├── .env.example      # Modelo de variáveis de ambiente
└── README.md         # Este arquivo
```

---

## ⚙️ Pré-requisitos

- Python 3.11 ou superior
- Conta gratuita no [MongoDB Atlas](https://www.mongodb.com/cloud/atlas)
- Conta gratuita no [Redis Cloud](https://redis.com/try-free/) ou [Upstash](https://upstash.com/)

---

## 🚀 Como Executar

### 1. Clone o repositório

```bash
git clone https://github.com/<seu-usuario>/projeto_nosql.git
cd projeto_nosql
```

### 2. Crie e ative um ambiente virtual

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env` com suas credenciais reais:

```
MONGO_URI=mongodb+srv://<usuario>:<senha>@<cluster>.mongodb.net/?retryWrites=true&w=majority
REDIS_HOST=<seu-endpoint>.redis.cloud
REDIS_PORT=6379
REDIS_PASSWORD=<sua-senha>
```

> **Dica:** As URIs de conexão são obtidas nos painéis do MongoDB Atlas e Redis Cloud conforme descrito abaixo.

### 5. Execute o script

```bash
python main.py
```

---

## 🔑 Como Obter as Credenciais

### MongoDB Atlas (gratuito — M0 Free Tier)

1. Acesse [mongodb.com/cloud/atlas](https://www.mongodb.com/cloud/atlas) e crie uma conta
2. Crie um cluster gratuito **M0**
3. Em **Database Access**, crie um usuário com senha
4. Em **Network Access**, adicione `0.0.0.0/0` (acesso de qualquer IP)
5. No cluster, clique em **Connect > Drivers > Python** e copie a URI de conexão

### Redis Cloud (gratuito — 30 MB)

1. Acesse [redis.com/try-free](https://redis.com/try-free/) e crie uma conta
2. Crie um banco de dados gratuito
3. Na dashboard do banco, vá em **Connect > Redis CLI** e copie:
   - **Endpoint** (host e porta)
   - **Password**

**Alternativa — Upstash (também gratuito):**
1. Acesse [upstash.com](https://upstash.com/) e crie uma conta
2. Crie um banco Redis
3. Copie host, porta e senha da aba **Details**

---

## 🔄 Fluxo do Cache Integrado

```
buscar_produto_com_cache("Notebook Gamer")
        │
        ▼
  Redis: chave produto:notebook_gamer
        │
   ┌────┴────┐
   │ HIT     │ MISS
   ▼         ▼
retorna   MongoDB.find_one({nome: ...})
cache          │
               ▼
         Redis.setex(chave, 60s, dados)
               │
               ▼
           retorna dados
```

Na **primeira chamada** os dados vêm do MongoDB e são gravados no Redis.  
Na **segunda chamada** (dentro de 60s) os dados vêm diretamente do Redis.

---

## 🧪 Saída Esperada

```
=======================================================
   Atividade NoSQL — MongoDB + Redis com Python
=======================================================
✅ Conectado ao MongoDB Atlas com sucesso.
✅ Conectado ao Redis com sucesso.

────────────────────────────────────────
  MONGODB — Operações CRUD
────────────────────────────────────────

📦 5 produtos inseridos no MongoDB.

🔍 Produtos com preço > R$10.00:
   - Café Especial: R$35.90 [bebidas]
   - Notebook Gamer: R$4500.00 [eletronicos]
   - Headset Bluetooth: R$199.99 [eletronicos]

✏️  Preço de 'Café Especial' atualizado para R$39.90.
🗑️  1 produto(s) da categoria 'papelaria' removido(s).

────────────────────────────────────────
  REDIS — Operações Básicas
────────────────────────────────────────

💬 Mensagem de boas-vindas: Bem-vindo ao sistema de produtos NoSQL! 🎉
👤 Usuário no Redis: {'nome': 'Maria Silva', 'email': 'maria@exemplo.com', 'perfil': 'admin'}
📋 Logs de acesso (4 registros):
   [2025-06-08T10:00:00] → login
   [2025-06-08T10:00:00] → listou produtos
   [2025-06-08T10:00:00] → atualizou preço
   [2025-06-08T10:00:00] → logout

────────────────────────────────────────
  CACHE INTEGRADO — Redis + MongoDB
────────────────────────────────────────

🔄 Cache MISS para 'Notebook Gamer' — buscando no MongoDB...
   ✅ Produto encontrado e armazenado no cache por 60s.
   Dados retornados: {'nome': 'Notebook Gamer', 'preco': 4500.0, 'categoria': 'eletronicos'}

   Segunda chamada (deve vir do cache):
⚡ Cache HIT para 'Notebook Gamer' (Redis) — TTL restante: 59s
   Dados retornados: {'nome': 'Notebook Gamer', 'preco': 4500.0, 'categoria': 'eletronicos'}

=======================================================
   Execução concluída com sucesso! ✅
=======================================================
```

---

## 📦 Dependências

| Biblioteca | Versão | Finalidade |
|---|---|---|
| `pymongo` | 4.7.2 | Driver MongoDB |
| `dnspython` | 2.6.1 | Resolução DNS para URIs `mongodb+srv://` |
| `redis` | 5.0.4 | Driver Redis |
| `python-dotenv` | 1.0.1 | Carregamento de variáveis de ambiente |
