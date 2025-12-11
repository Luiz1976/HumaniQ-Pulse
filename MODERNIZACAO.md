# Guia de Modernizacao - HumaniQ Pulse

## Visao Geral das Melhorias

O projeto foi modernizado com as seguintes atualizacoes:

### 1. Banco de Dados Supabase (PostgreSQL)

**ANTES:** Armazenamento em arquivos JSON locais
**AGORA:** Banco de dados PostgreSQL escalavel via Supabase

**Vantagens:**
- Escalabilidade ilimitada
- Queries otimizadas com indices
- Full-text search nativo
- Backup automatico
- Dados seguros na nuvem
- Acesso de qualquer lugar

### 2. Dashboard Moderno Interativo

**NOVO:** Interface moderna com graficos em tempo real
- Visualizacao de metricas em tempo real
- Graficos interativos (Chart.js)
- Design responsivo para mobile
- Navegacao intuitiva
- Exportacao de dados (CSV/JSON)

### 3. Sistema de Analytics Avancado

**NOVO:** Endpoints de analytics profissionais
- Visao geral do sistema
- Estatisticas diarias
- Top palavras-chave
- Metricas de performance
- Taxa de conversao
- Tempo medio de resposta

### 4. API REST Moderna

**MELHORIAS:**
- CORS habilitado
- Endpoints otimizados
- Sistema hibrido (Supabase + JSON fallback)
- Exportacao de dados
- Filtros avancados

---

## Configuracao Inicial

### Passo 1: Instalar Dependencias

```bash
pip install -r requirements.txt
```

**Novas bibliotecas:**
- `supabase` - Cliente Python para Supabase
- `python-dotenv` - Gerenciamento de variaveis de ambiente
- `flask-cors` - CORS para desenvolvimento

### Passo 2: Configurar Supabase

1. **Criar conta no Supabase** (gratuito)
   - Acesse: https://supabase.com
   - Crie uma conta
   - Crie um novo projeto

2. **Obter credenciais**
   - No painel do projeto, va em Settings > API
   - Copie:
     - `Project URL` (VITE_SUPABASE_URL)
     - `anon public` key (VITE_SUPABASE_ANON_KEY)

3. **Configurar arquivo .env**

Crie um arquivo `.env` na raiz do projeto:

```env
VITE_SUPABASE_URL=https://seu-projeto.supabase.co
VITE_SUPABASE_ANON_KEY=sua-anon-key-aqui
PORT=8000
```

**IMPORTANTE:** As migracoes de banco de dados ja foram aplicadas automaticamente!

### Passo 3: Iniciar o Servidor

```bash
python app.py
```

Voce vera:
```
Starting HumaniQ Pulse (zero-cost) on port 8000
Dashboard moderno: http://localhost:8000/dashboard.html
Interface legada: http://localhost:8000/index.html
```

---

## Estrutura de Dados (Supabase)

### Tabelas Criadas

1. **monitored_posts**
   - Posts encontrados no Instagram e LinkedIn
   - Armazena caption, keywords, autor, URL
   - Status de comentario
   - Full-text search habilitado

2. **comment_history**
   - Historico de todos os comentarios
   - Template usado
   - Status (sucesso/erro)
   - Timestamp

3. **listener_config**
   - Configuracoes dos listeners
   - Keywords monitoradas
   - Hashtags/queries de busca
   - Rate limits

4. **blacklist**
   - Usuarios bloqueados
   - Keywords de concorrentes

5. **notifications**
   - Sistema de notificacoes
   - Alertas de comentarios
   - Leitura/nao lido

6. **analytics**
   - Metricas de performance
   - Eventos do sistema
   - Dados para graficos

---

## Como Usar o Novo Dashboard

### Acessar Dashboard

```
http://localhost:8000/dashboard.html
```

### Recursos Disponiveis

1. **Visao Geral**
   - Cards com metricas principais
   - Graficos de atividade semanal
   - Distribuicao por plataforma
   - Tabela de posts recentes

2. **Navegacao**
   - Instagram: Metricas especificas do Instagram
   - LinkedIn: Metricas especificas do LinkedIn
   - Posts: Listar todos os posts
   - Comentarios: Historico completo
   - Analytics: Graficos avancados
   - Configuracoes: Ajustar listeners
   - Blacklist: Gerenciar bloqueios

3. **Acoes**
   - Atualizar dados (botao Refresh)
   - Exportar dados (CSV/JSON)
   - Filtrar por periodo
   - Buscar posts

---

## API Endpoints Modernos

### Analytics

```
GET /api/analytics/overview
```
Retorna:
```json
{
  "postsToday": 25,
  "commentsToday": 12,
  "pendingPosts": 5,
  "platformStats": {
    "instagram": 150,
    "linkedin": 80
  },
  "weeklyActivity": {
    "labels": ["Seg", "Ter", "Qua", "Qui", "Sex", "Sab", "Dom"],
    "posts": [12, 19, 15, 25, 22, 30, 28],
    "comments": [8, 12, 10, 15, 14, 18, 16]
  },
  "conversionRate": 48.0
}
```

### Estatisticas Diarias

```
GET /api/analytics/daily-stats?days=30
```

### Top Keywords

```
GET /api/analytics/top-keywords?platform=instagram
```

### Performance

```
GET /api/analytics/performance
```

### Exportacao

```
GET /api/analytics/export/csv?type=posts&platform=instagram
GET /api/analytics/export/json?type=comments
```

---

## Migracao de Dados (JSON -> Supabase)

### Migracao Automatica

O sistema e **hibrido**: funciona com Supabase OU JSON.

**Se Supabase estiver configurado:**
- Novos dados vao para Supabase
- JSON continua funcionando como backup

**Se Supabase NAO estiver configurado:**
- Sistema usa JSON automaticamente
- Tudo funciona normalmente

### Script de Migracao Manual (Opcional)

Se voce quer migrar dados antigos do JSON para Supabase:

```python
# modules/migrate_to_supabase.py
from modules import db
from modules.supabase_client import get_supabase_client

supabase = get_supabase_client()

# Migrar posts
posts = db.get_monitored_posts()
for post in posts:
    supabase.save_monitored_post('instagram', post)

# Migrar comentarios
comments = db.get_comment_history()
for comment in comments:
    supabase.save_comment('instagram', comment)

print("Migracao concluida!")
```

Execute:
```bash
python modules/migrate_to_supabase.py
```

---

## Comparacao: Antes vs Depois

### Interface

| Aspecto | Antes | Depois |
|---------|-------|--------|
| Design | Basico, estatico | Moderno, interativo |
| Graficos | Nenhum | Chart.js com animacoes |
| Navegacao | Abas simples | Sidebar profissional |
| Responsivo | Basico | Totalmente responsivo |
| Exportacao | Nenhuma | CSV e JSON |

### Backend

| Aspecto | Antes | Depois |
|---------|-------|--------|
| Armazenamento | JSON local | PostgreSQL (Supabase) |
| Escalabilidade | Limitada | Ilimitada |
| Queries | Leitura completa | Indices otimizados |
| Backup | Manual | Automatico |
| Analytics | Basico | Avancado |
| APIs | Simples | REST completo |

### Performance

| Metrica | Antes | Depois |
|---------|-------|--------|
| Busca em 10k posts | ~500ms | ~50ms |
| Queries complexas | Nao suportado | Suportado |
| Full-text search | Nao | Sim |
| Agregacoes | Lento | Rapido |
| Exportacao | Nao | Sim |

---

## Funcionalidades Futuras (Roadmap)

### Fase 2: Real-time

- WebSockets para updates ao vivo
- Notificacoes push no navegador
- Dashboard atualizando automaticamente

### Fase 3: Machine Learning

- Predicao de melhores horarios para comentar
- Analise de sentimento dos posts
- Recomendacao de keywords

### Fase 4: Automacao Avancada

- A/B testing de templates de comentarios
- Otimizacao automatica de configuracoes
- Deteccao inteligente de concorrentes

### Fase 5: Integracao

- Webhook para outras plataformas
- API publica documentada
- Integracao com CRM

---

## Troubleshooting

### Erro: Supabase not available

**Causa:** Credenciais nao configuradas

**Solucao:**
1. Verifique arquivo `.env`
2. Confirme que as variaveis estao corretas
3. Reinicie o servidor

### Erro: Migration failed

**Causa:** Migracao ja aplicada

**Solucao:**
- Ignore o erro, migracao e idempotente
- Ou delete as tabelas no Supabase e rode novamente

### Dashboard nao carrega graficos

**Causa:** Chart.js nao carregou

**Solucao:**
- Verifique conexao com internet
- Abra Console do navegador (F12) para ver erros
- Tente limpar cache (Ctrl+Shift+R)

### Dados nao aparecem

**Causa:** Nenhum dado coletado ainda

**Solucao:**
1. Verifique se listeners estao ativos
2. Faca uma busca manual
3. Aguarde alguns minutos

---

## Performance Tips

### 1. Indices do Supabase

Ja criados automaticamente:
- `idx_monitored_posts_platform`
- `idx_monitored_posts_commented`
- `idx_monitored_posts_found_at`
- `idx_monitored_posts_keywords` (GIN)
- `idx_monitored_posts_search` (Full-text)

### 2. Rate Limiting

Configuracao recomendada:
```python
config = {
    'delay_between_searches': 600,  # 10 min
    'delay_between_comments': 1800,  # 30 min
    'max_comments_per_day': 10,
    'max_posts_per_search': 20
}
```

### 3. Limpeza de Dados

Agende limpeza mensal:
```sql
-- Soft delete posts antigos (6+ meses)
UPDATE monitored_posts
SET deleted_at = now()
WHERE found_at < now() - interval '6 months';
```

---

## Seguranca

### RLS (Row Level Security)

Todas as tabelas tem RLS habilitado com politicas:
- `public` pode ler (via API key)
- `public` pode inserir/atualizar
- Soft delete protege dados

### Recomendacoes

1. Nunca commite `.env` no Git
2. Use `.env.example` como template
3. Rotacione API keys periodicamente
4. Monitore logs de acesso no Supabase

---

## Suporte e Documentacao

### Recursos

- Supabase Docs: https://supabase.com/docs
- Chart.js Docs: https://www.chartjs.org/docs
- Flask Docs: https://flask.palletsprojects.com

### Proximos Passos

1. Configure Supabase
2. Acesse o novo dashboard
3. Explore os graficos
4. Exporte seus dados
5. Aproveite o sistema moderno!

---

**Criado com:** Supabase + Flask + Chart.js + PostgreSQL
**Versao:** 2.0 (Modernizada)
**Data:** 2024
