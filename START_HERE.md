# START HERE - Comece Aqui

## HumaniQ Pulse 2.0 - Sistema Modernizado

### O que mudou?

Seu projeto foi **completamente modernizado**! Agora voce tem:

- Dashboard interativo com graficos em tempo real
- Banco de dados PostgreSQL escalavel (Supabase)
- Sistema de analytics profissional
- Exportacao de dados (CSV/JSON)
- API REST moderna
- Interface responsiva

---

## Inicio Rapido (3 passos)

### 1. Instalar

```bash
python setup.py
```

Ou manualmente:
```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configurar (OPCIONAL)

Se quiser usar Supabase (recomendado):

```bash
cp .env.example .env
```

Edite `.env` e adicione suas credenciais do Supabase.

**Nao tem Supabase?** Sem problema! O sistema funciona com JSON.

### 3. Iniciar

```bash
python app.py
```

Acesse:
- Dashboard moderno: http://localhost:8000/dashboard.html
- Interface legada: http://localhost:8000/index.html

---

## Proximos Passos

### Conectar Instagram

1. Acesse http://localhost:8000
2. Clique "Conectar Instagram"
3. Digite usuario e senha
4. Ative listener
5. Faca busca manual

### Conectar LinkedIn

1. Acesse http://localhost:8000
2. Clique "Conectar LinkedIn"
3. Digite email e senha
4. Ative listener
5. Faca busca manual

---

## Recursos Novos

### Dashboard Moderno

- **Metricas em tempo real**
  - Posts encontrados hoje
  - Comentarios feitos
  - Taxa de conversao
  - Posts pendentes

- **Graficos interativos**
  - Atividade semanal (linha)
  - Distribuicao por plataforma (rosca)

- **Tabela de posts**
  - Filtros
  - Busca
  - Exportacao

### APIs de Analytics

```bash
# Visao geral
curl http://localhost:8000/api/analytics/overview

# Estatisticas diarias
curl http://localhost:8000/api/analytics/daily-stats

# Top keywords
curl http://localhost:8000/api/analytics/top-keywords

# Performance
curl http://localhost:8000/api/analytics/performance

# Exportar CSV
curl http://localhost:8000/api/analytics/export/csv?type=posts

# Exportar JSON
curl http://localhost:8000/api/analytics/export/json?type=comments
```

---

## Documentacao

### Guias Disponiveis

1. **INSTALACAO_RAPIDA.md**
   - Setup em 5 minutos
   - Troubleshooting basico

2. **MODERNIZACAO.md**
   - Guia completo de todas as mudancas
   - Comparacao antes/depois
   - Configuracao detalhada
   - Migracao de dados

3. **GUIA_RAPIDO.md**
   - Guia especifico do Instagram
   - Configuracoes recomendadas
   - Checklist diario

4. **CHANGELOG.md**
   - Todas as mudancas detalhadas
   - Novos arquivos
   - Melhorias de performance

5. **README.md**
   - Documentacao original
   - Recursos basicos

---

## Comparacao Rapida

### Antes
- Armazenamento JSON local
- Interface basica
- Sem graficos
- Sem exportacao
- Queries lentas

### Agora
- PostgreSQL escalavel (Supabase)
- Dashboard moderno
- Graficos interativos
- Exportacao CSV/JSON
- Queries otimizadas com indices
- Full-text search
- APIs de analytics
- Sistema hibrido (funciona com/sem Supabase)

---

## FAQ Rapido

### Preciso configurar Supabase?

**Nao!** O sistema funciona perfeitamente com JSON (modo legado).

Supabase e **recomendado** para:
- Escalabilidade
- Graficos melhores
- Performance
- Backup automatico

### Meus dados antigos serao perdidos?

**Nao!** O sistema e retrocompativel.

- Dados JSON continuam funcionando
- Interface antiga ainda funciona
- Migracao e opcional

### Como migrar dados para Supabase?

Automatico: Novos dados vao para Supabase quando configurado.

Manual (opcional): Veja `MODERNIZACAO.md` secao "Migracao de Dados".

### Quanto custa?

**Tudo gratuito!**

- Supabase: Plano gratuito (500MB storage, 50k users)
- Todas as bibliotecas: Open-source
- Sem custos mensais

---

## Estrutura de Arquivos Importantes

```
project/
├── app.py                    # Backend principal
├── setup.py                  # Instalador automatico
├── .env.example              # Template de config
│
├── modules/
│   ├── supabase_client.py   # Cliente Supabase (NOVO)
│   ├── api_routes.py        # Analytics APIs (NOVO)
│   ├── instagram_listener.py
│   ├── linkedin_listener.py
│   └── db.py                # JSON fallback
│
├── frontend/
│   ├── dashboard.html       # Dashboard moderno (NOVO)
│   └── index.html           # Interface legada
│
└── storage/                 # Dados JSON (backup)
    ├── monitored_posts.json
    ├── comment_history.json
    └── ...
```

---

## Comandos Uteis

### Desenvolvimento

```bash
# Iniciar servidor
python app.py

# Instalar dependencias
pip install -r requirements.txt

# Instalar navegadores
playwright install chromium
```

### Producao

```bash
# Rodar em background
nohup python app.py &

# Ver logs
tail -f nohup.out

# Parar servidor
pkill -f "python app.py"
```

### Manutencao

```bash
# Backup JSON
cp -r storage/ storage_backup/

# Limpar logs antigos
rm storage/logs.json

# Exportar dados
curl http://localhost:8000/api/analytics/export/json > backup.json
```

---

## Troubleshooting Comum

### Erro: Module not found

```bash
pip install -r requirements.txt
```

### Erro: Port 8000 in use

Mude a porta:
```bash
PORT=8080 python app.py
```

### Dashboard nao carrega

1. Limpe cache do navegador (Ctrl+Shift+R)
2. Verifique Console (F12)
3. Confirme que servidor esta rodando

### Graficos nao aparecem

Verifique conexao com internet (Chart.js e carregado do CDN).

---

## Suporte

### Logs

Verifique erros em:
- Terminal onde `python app.py` esta rodando
- `storage/logs.json`
- Console do navegador (F12)

### Debug

```python
# Ative modo debug no .env
DEBUG=True

# Ou no codigo (app.py)
app.run(debug=True)
```

---

## Proximo Nivel

Depois de testar o basico, explore:

1. **Customizar keywords**
   - Ajuste palavras-chave monitoradas
   - Adicione hashtags relevantes

2. **Configurar blacklist**
   - Bloqueie concorrentes
   - Filtre keywords indesejaveis

3. **Otimizar rate limits**
   - Ajuste delays entre comentarios
   - Configure limites diarios

4. **Exportar dados**
   - Use APIs de analytics
   - Gere relatorios CSV

5. **Integrar com outras ferramentas**
   - Webhooks
   - CRM
   - Analytics externos

---

## Pronto para Comecar?

Execute:

```bash
python setup.py
```

E siga as instrucoes!

**Boa sorte com seu sistema modernizado!**
