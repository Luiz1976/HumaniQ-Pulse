#!/usr/bin/env python3
"""
Teste de Login LinkedIn - Diagnóstico
Mostra erros detalhados do LinkedIn
"""
import sys

print("=" * 60)
print("🔍 DIAGNÓSTICO DE LOGIN LINKEDIN")
print("=" * 60)
print()

# Verificar biblioteca
try:
    from linkedin_api import Linkedin
    print("✅ Biblioteca 'linkedin-api' instalada (versão 2.3.1)")
except ImportError:
    print("❌ Biblioteca 'linkedin-api' NÃO instalada!")
    print("Execute: pip install linkedin-api")
    sys.exit(1)

print()
print("📝 Insira suas credenciais do LinkedIn:")
print("(Use EMAIL completo, não username)")
print()

email = input("Email: ").strip()
password = input("Senha: ").strip()

if not email or not password:
    print("❌ Email e senha são obrigatórios!")
    sys.exit(1)

if '@' not in email:
    print("⚠️ ATENÇÃO: O email parece estar no formato errado!")
    print("Use: seu@email.com (não @username)")
    confirm = input("Continuar mesmo assim? (s/n): ")
    if confirm.lower() != 's':
        sys.exit(0)

print()
print("🔄 Tentando fazer login no LinkedIn...")
print(f"Email: {email}")
print("Senha: " + "*" * len(password))
print()

try:
    # Tentar login
    api = Linkedin(email, password)
    
    # Testar se deu certo pegando perfil
    profile = api.get_profile()
    
    print("=" * 60)
    print("✅ LOGIN BEM-SUCEDIDO!")
    print("=" * 60)
    print()
    print(f"Nome: {profile.get('firstName', '')} {profile.get('lastName', '')}")
    print(f"Headline: {profile.get('headline', 'N/A')}")
    print()
    print("🎉 Suas credenciais estão corretas!")
    print("Agora você pode usá-las no botão 'Conectar LinkedIn'")
    print()
    
except Exception as e:
    print("=" * 60)
    print("❌ ERRO AO FAZER LOGIN")
    print("=" * 60)
    print()
    print(f"Tipo de erro: {type(e).__name__}")
    print(f"Mensagem: {str(e)}")
    print()
    
    # Diagnóstico detalhado
    error_str = str(e).lower()
    
    if 'bad_username_or_password' in error_str or 'password' in error_str:
        print("🔍 DIAGNÓSTICO:")
        print("├─ Email ou senha incorretos")
        print("├─ Verifique:")
        print("│  • Email está correto? (formato: nome@email.com)")
        print("│  • Senha está correta? (maiúsculas/minúsculas)")
        print("│  • Consegue fazer login manual em linkedin.com?")
        print("└─ Tente copiar/colar as credenciais")
        
    elif 'challenge' in error_str or '2fa' in error_str or 'verification' in error_str:
        print("🔍 DIAGNÓSTICO:")
        print("├─ LinkedIn pediu verificação adicional")
        print("├─ Isso pode ser:")
        print("│  • Autenticação em 2 fatores (2FA)")
        print("│  • Captcha")
        print("│  • Verificação de segurança")
        print("└─ SOLUÇÃO: Desative 2FA em:")
        print("   https://www.linkedin.com/mypreferences/d/categories/account")
        
    elif 'rate' in error_str or 'limit' in error_str:
        print("🔍 DIAGNÓSTICO:")
        print("├─ Muitas tentativas de login")
        print("└─ SOLUÇÃO: Aguarde 15-30 minutos e tente novamente")
        
    else:
        print("🔍 DIAGNÓSTICO:")
        print("├─ Erro desconhecido")
        print("├─ Isso pode ser:")
        print("│  • LinkedIn bloqueando automação")
        print("│  • Conta com restrições")
        print("│  • Problema de rede")
        print("└─ Tente:")
        print("   1. Aguardar alguns minutos")
        print("   2. Verificar se consegue login manual")
        print("   3. Criar conta LinkedIn dedicada para automação")
    
    print()
    sys.exit(1)
