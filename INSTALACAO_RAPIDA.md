# Instalacao Rapida - HumaniQ Pulse Modernizado

## Setup em 5 Minutos

### 1. Instalar Dependencias

```bash
pip install -r requirements.txt
playwright install chromium
```

### 2. Configurar Supabase (OPCIONAL - mas recomendado)

Acesse https://supabase.com e crie um projeto gratuito.

Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

Edite `.env` e adicione suas credenciais:
```env
VITE_SUPABASE_URL=https://seu-projeto.supabase.co
VITE_SUPABASE_ANON_KEY=sua-chave-aqui
```

**NOTA:** Se nao configurar Supabase, o sistema usara JSON (funciona normalmente).

### 3. Iniciar Servidor

```bash
python app.py
```

### 4. Acessar Interfaces

**Dashboard Moderno:**
```
http://localhost:8000/dashboard.html
```

**Interface Legada:**
```
http://localhost:8000/index.html
```

---

## Proximo Passo: Conectar Instagram/LinkedIn

### Instagram

1. Clique em "Conectar Instagram"
2. Digite usuario e senha
3. Ative o listener
4. Faca primeira busca

### LinkedIn

1. Clique em "Conectar LinkedIn"
2. Digite email e senha
3. Ative o listener
4. Faca primeira busca

---

## Modo de Operacao

O sistema tem 2 modos:

### Modo JSON (Padrao)
- Funciona sem configuracao
- Dados em `storage/*.json`
- Bom para testes

### Modo Supabase (Recomendado)
- Escalavel e profissional
- Graficos e analytics avancados
- Backup automatico na nuvem
- Configure apenas o `.env`

---

## Troubleshooting Rapido

### Erro ao instalar dependencias

```bash
# Use Python 3.8+
python --version

# Atualize pip
pip install --upgrade pip

# Instale novamente
pip install -r requirements.txt
```

### Playwright nao funciona

```bash
# Instale navegadores
playwright install

# Ou apenas Chromium
playwright install chromium
```

### Porta 8000 ocupada

Mude a porta no `.env`:
```env
PORT=8080
```

---

## Dicas Iniciais

1. Comece com limites conservadores (5 comentarios/dia)
2. Monitore logs nas primeiras 24h
3. Ajuste keywords conforme necessidade
4. Use blacklist para concorrentes
5. Exporte dados semanalmente

---

## Recursos

- Guia completo: `MODERNIZACAO.md`
- Guia Instagram: `GUIA_RAPIDO.md`
- Documentacao original: `README.md`

---

**Pronto para usar!** O sistema e 100% automatico apos configuracao inicial.
