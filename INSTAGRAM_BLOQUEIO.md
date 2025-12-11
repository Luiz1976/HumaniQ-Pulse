# Soluções para Bloqueio do Instagram

## ❌ Problema
```
Erro ao fazer login: We can send you an email to help you get back
into your account. If you are sure that the password is correct, then
change your IP address, because it is added to the blacklist of the
Instagram Server
```

Este erro ocorre porque o Instagram detectou tentativas de login via API não oficial e bloqueou seu IP.

---

## ✅ Soluções (em ordem de facilidade)

### 1️⃣ Login pelo App Mobile Primeiro (RECOMENDADO)

**Por que funciona:** O Instagram confia mais em logins do app mobile oficial.

**Passos:**
1. Abra o **app Instagram** no seu celular
2. Faça login com a mesma conta
3. Navegue normalmente (veja stories, dê likes, comente)
4. **Aguarde 10-15 minutos**
5. Tente fazer login novamente aqui

**Dica:** Use o mesmo WiFi/rede que o computador está usando.

---

### 2️⃣ Usar Proxy/VPN

**Configuração:**

1. Obtenha um proxy gratuito de sites como:
   - https://www.webshare.io/ (10 proxies grátis)
   - https://proxyscrape.com/
   - Ou use uma VPN (ProtonVPN, Windscribe têm planos grátis)

2. Adicione o proxy no arquivo `storage/config.json`:
   ```json
   {
     "AUTOMATIC_POSTING": false,
     "MODE": "simulate",
     "INSTAGRAM_PROXY": "http://usuario:senha@ip:porta"
   }
   ```

   Exemplo:
   ```json
   {
     "AUTOMATIC_POSTING": false,
     "MODE": "simulate",
     "INSTAGRAM_PROXY": "http://123.45.67.89:8080"
   }
   ```

3. Reinicie o servidor e tente fazer login novamente

---

### 3️⃣ Aguardar e Tentar Novamente

**Tempo de espera:** 24-48 horas

O Instagram pode desbloquear seu IP automaticamente após um período.

**Durante a espera:**
- Use o Instagram normalmente pelo app mobile
- Não tente fazer login repetidamente (piora o bloqueio)

---

### 4️⃣ Usar Outro Dispositivo/Rede

**Opções:**
- Conecte via **hotspot do celular** (IP diferente)
- Use outro computador em outra rede
- Vá para um café/biblioteca com WiFi público

---

### 5️⃣ Criar Nova Conta (Último Recurso)

Se a conta está muito bloqueada:
1. Crie uma nova conta Instagram
2. Use-a por alguns dias normalmente
3. Depois tente conectar aqui

---

## 🔧 Verificar se o Proxy Está Funcionando

Após configurar o proxy, verifique os logs em http://localhost:8000:

```
[INFO] Using proxy: http://123.45.67.89:8080
[INFO] Attempting Instagram login for usuario
```

---

## 💡 Dicas para Evitar Bloqueios Futuros

1. **Não faça login/logout repetidamente**
2. **Use delays entre ações** (já configurado no código)
3. **Mantenha a sessão salva** (não faça login toda hora)
4. **Use proxy rotativo** se postar muito
5. **Simule comportamento humano** (não poste 100 vezes por dia)

---

## 🆘 Se Nada Funcionar

Entre em contato com o suporte do Instagram e explique que:
- Você esqueceu a senha
- Quer recuperar a conta
- Não consegue fazer login

Eles podem desbloquear manualmente.
