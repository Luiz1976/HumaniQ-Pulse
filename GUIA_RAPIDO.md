# Guia Rápido: Escuta Ativa Instagram - HumaniQ AI

## 🚀 Início Rápido

### 1. Reiniciar o Servidor

O servidor `python app.py` está rodando há mais de 1 hora. Para carregar os novos módulos, você precisa reiniciá-lo:

```powershell
# Parar o servidor atual (Ctrl+C no terminal onde está rodando)
# Ou fechar o terminal e abrir um novo

# Navegar para o diretório
cd c:\Users\ALICEBELLA\Desktop\3\humaniq_pulse_zero_cost

# Ativar venv
venv\Scripts\activate

# Iniciar servidor
python app.py
```

### 2. Acessar Interface

Abra o navegador em: **http://localhost:8000**

### 3. Conectar Instagram (se ainda não conectou)

1. Clique em **"📸 Conectar Instagram"**
2. Digite usuário e senha
3. Aguarde confirmação
4. Status deve mudar para **"✓ Instagram Conectado"**

### 4. Ativar Escuta Ativa

Na seção **"🎯 Escuta Ativa Instagram"**:

1. Clique no botão **toggle** (à direita)
2. Status deve mudar para **"ATIVO"**
3. Métricas começarão a aparecer

### 5. Fazer Primeira Busca

1. Clique em **"🔍 Buscar Agora"**
2. Confirme a ação
3. Aguarde 1-2 minutos
4. Verifique a aba **"Posts Monitorados"**
5. Acompanhe os **logs** na parte inferior

---

## ⚙️ Configurações Recomendadas (Primeiro Uso)

### Configurações Conservadoras

Clique em **"⚙️ Configurações"** e ajuste:

```
Delay entre comentários: 30 minutos (padrão)
Limite diário de comentários: 5 comentários (reduzir de 10 para 5)
Posts por busca: 10 (reduzir de 20 para 10)
```

**Por quê?** Começar conservador evita bloqueios do Instagram.

### Adicionar Concorrentes à Blacklist

Se você conhece concorrentes, bloqueie-os:

1. Clique em **"🚫 Blacklist"**
2. Adicione usernames de concorrentes
3. Adicione palavras-chave de produtos concorrentes

**Exemplos:**
- Usernames: `@concorrente1`, `@concorrente2`
- Keywords: `produto_x`, `marca_y`

---

## 📊 Monitoramento

### O que Observar

**Métricas principais:**
- **Posts Encontrados Hoje** - Quantos posts relevantes foram achados
- **Comentários Hoje** - Quantos comentários foram feitos
- **Posts Pendentes** - Quantos posts aguardam comentário

**Aba de Notificações 🔔:**
- Clique na aba **"🔔 Notificações"** para ver alertas de comentários
- Cada notificação mostra:
  - Data/hora do comentário
  - Username do post original
  - Keywords encontradas
  - Texto do comentário postado
  - **Link direto para o post no Instagram**

**Logs importantes:**
- ✅ `"Found relevant post"` - Ótimo! Post encontrado
- ✅ `"Comment posted successfully"` - Comentário feito
- ✅ `"[NOTIFICAÇÃO]"` - Alerta de comentário enviado
- ⚠️ `"Instagram rate limit"` - **ATENÇÃO!** Pausar listener
- ❌ `"Instagram session expired"` - Fazer login novamente

### Frequência de Verificação

**Primeiros 3 dias:**
- Verificar a cada 2-3 horas
- Acompanhar logs atentamente
- Ajustar configurações se necessário

**Após estabilização:**
- Verificar 1-2 vezes por dia
- Revisar métricas semanalmente

---

## 🎯 Fluxo de Trabalho Automático

### Como Funciona

```
1. A cada 15 minutos:
   → Busca posts nas hashtags configuradas
   → Filtra por palavras-chave
   → Verifica blacklist
   → Salva posts relevantes

2. A cada 30 minutos:
   → Processa fila de comentários
   → Gera comentário personalizado
   → Posta no Instagram
   → Registra no histórico

3. A cada 6 horas:
   → Varredura retroativa incremental
   → Busca posts antigos
   → Adiciona à fila
```

### Comentários Automáticos

O sistema usa **10 templates diferentes** com técnicas de PNL:

**Exemplo 1 (Empático):**
> "Entendo perfeitamente sua dúvida sobre riscos psicossociais. A nova NR01 realmente trouxe desafios, mas também oportunidades! A HumaniQ AI desenvolveu uma solução 100% online que simplifica todo o processo de mapeamento. Dá uma olhada: www.humaniqai.com.br 🚀"

**Exemplo 2 (Educativo):**
> "Ótima discussão sobre a nova NR01! Para quem está buscando conformidade, vale conhecer ferramentas que automatizam o mapeamento de riscos psicossociais. A HumaniQ AI é uma delas e é totalmente digital. Confira: www.humaniqai.com.br 💡"

**Variação automática:** Cada comentário é ligeiramente diferente para evitar detecção de spam.

---

## 🔧 Ações Manuais

### Comentar em Post Específico

1. Vá para a aba **"Posts Monitorados"**
2. Encontre um post pendente
3. Clique em **"Comentar"**
4. Confirme a ação
5. Verifique no Instagram se comentário foi postado

### Varredura Retroativa

Para buscar posts antigos:

1. Clique em **"⏮️ Varredura Retroativa"**
2. Defina quantos dias (ex: 7 dias)
3. Clique em **"Iniciar Varredura"**
4. Acompanhe progresso nos logs

**⚠️ Atenção:** Varreduras longas (30+ dias) podem levar horas!

---

## ⚠️ Problemas Comuns

### "Instagram rate limit"

**Causa:** Muitas ações muito rápido

**Solução:**
1. Pausar listener (toggle OFF)
2. Aguardar 24 horas
3. Reduzir limite diário para 3-5 comentários
4. Aumentar delay para 45-60 minutos
5. Reativar

### "Instagram session expired"

**Causa:** Sessão expirou ou conta bloqueada

**Solução:**
1. Fazer login novamente
2. Se não conseguir, verificar se conta foi bloqueada
3. Aguardar desbloqueio (24-48h)

### Nenhum post encontrado

**Causas possíveis:**
- Hashtags não têm posts recentes
- Palavras-chave muito específicas
- Todos os posts são de concorrentes (blacklist)

**Solução:**
1. Verificar hashtags nas configurações
2. Adicionar mais hashtags relacionadas
3. Revisar blacklist (pode estar bloqueando demais)

### Comentários não estão sendo feitos

**Verificar:**
- Listener está ATIVO?
- Limite diário foi atingido?
- Há posts pendentes?
- Instagram está online?

---

## 📈 Otimização Gradual

### Semana 1: Conservador
```
Limite diário: 5 comentários
Delay: 30 minutos
Posts por busca: 10
```

### Semana 2-3: Moderado (se sem bloqueios)
```
Limite diário: 10 comentários
Delay: 20 minutos
Posts por busca: 15
```

### Semana 4+: Agressivo (se tudo OK)
```
Limite diário: 15-20 comentários
Delay: 15 minutos
Posts por busca: 20
```

**⚠️ Nunca exceder 30 comentários/dia!**

---

## 🎯 Métricas de Sucesso

### Objetivos Iniciais (Mês 1)

- ✅ 10-20 posts encontrados por dia
- ✅ 5-10 comentários feitos por dia
- ✅ 0 bloqueios do Instagram
- ✅ Taxa de erro < 5%

### Objetivos Médio Prazo (Mês 2-3)

- ✅ 30-50 posts encontrados por dia
- ✅ 15-20 comentários feitos por dia
- ✅ Taxa de conversão > 2% (cliques na landing page)

### Como Medir Conversão

Você precisará adicionar tracking na landing page (Google Analytics, UTM params, etc.) para medir quantos visitantes vieram do Instagram.

**Sugestão:** Use link com UTM:
```
www.humaniqai.com.br?utm_source=instagram&utm_medium=comment&utm_campaign=nr01
```

---

## 🔐 Segurança

### Boas Práticas

✅ **Use conta dedicada** (não a conta principal)  
✅ **Monitore diariamente** (primeiros 7 dias)  
✅ **Comece devagar** (5 comentários/dia)  
✅ **Varie os comentários** (sistema já faz isso)  
✅ **Respeite rate limits** (sistema já faz isso)  

❌ **Não use conta principal da empresa**  
❌ **Não aumente limites muito rápido**  
❌ **Não ignore avisos de rate limit**  
❌ **Não comente em posts privados**  

---

## 📞 Suporte

### Logs Detalhados

Para ver logs completos:

1. Acesse: `c:\Users\ALICEBELLA\Desktop\3\humaniq_pulse_zero_cost\storage\logs.json`
2. Procure por erros recentes
3. Copie mensagens de erro para análise

### Arquivos de Dados

**Posts monitorados:**
`storage/monitored_posts.json`

**Comentários feitos:**
`storage/comment_history.json`

**Blacklist:**
`storage/blacklist.json`

**Configuração:**
`storage/config.json` (procure por `LISTENER`)

---

## ✅ Checklist Diário (Primeiros 7 Dias)

- [ ] Verificar se listener está ATIVO
- [ ] Revisar posts encontrados hoje
- [ ] Revisar comentários feitos hoje
- [ ] Verificar logs para erros
- [ ] Confirmar que não há rate limits
- [ ] Ajustar configurações se necessário

---

## 🚀 Próximos Passos

1. **Reiniciar servidor** (importante!)
2. **Fazer login no Instagram**
3. **Ativar listener**
4. **Fazer primeira busca manual**
5. **Aguardar 30 minutos**
6. **Verificar se comentário foi feito**
7. **Monitorar por 24h**
8. **Ajustar configurações conforme necessário**

---

**Boa sorte! 🎯**

Se tiver dúvidas, consulte o [walkthrough.md](file:///C:/Users/ALICEBELLA/.gemini/antigravity/brain/2ed4a16a-f99b-4507-8708-11a1705fef1d/walkthrough.md) para documentação completa.
