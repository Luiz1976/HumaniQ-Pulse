#!/usr/bin/env python3
"""
Script para conectar ao LinkedIn - 100% GRATUITO
Usa a biblioteca linkedin-api (open-source, sem custos)
"""
import requests
import json

print("=" * 50)
print("CONEXÃO LINKEDIN - 100% GRATUITO")
print("=" * 50)
print()

# Solicitar credenciais
email = input("Digite seu email do LinkedIn: ")
password = input("Digite sua senha do LinkedIn: ")

print()
print("Conectando ao LinkedIn...")
print()

try:
    # Fazer login via API local (sem custos)
    response = requests.post(
        'http://localhost:8000/api/linkedin/login',
        json={'email': email, 'password': password},
        timeout=30
    )
    
    result = response.json()
    
    if result.get('ok'):
        print("✅ SUCESSO! Conectado ao LinkedIn")
        print(f"Mensagem: {result.get('message')}")
        
        # Verificar sessão
        print()
        print("Verificando sessão...")
        session_check = requests.get('http://localhost:8000/api/linkedin/check-session')
        session_data = session_check.json()
        
        if session_data.get('logged_in'):
            print("✅ Sessão ativa e válida!")
            
            # Verificar status do listener
            print()
            print("Status do LinkedIn Listener:")
            status = requests.get('http://localhost:8000/api/linkedin/status')
            status_data = status.json()
            
            print(f"  - Ativado: {status_data.get('enabled', False)}")
            print(f"  - Comentários hoje: {status_data.get('comments_today', 0)}")
            print(f"  - Limite diário: {status_data.get('max_comments_per_day', 15)}")
            print(f"  - Posts monitorados: {status_data.get('total_monitored_posts', 0)}")
            
            print()
            print("🎉 Tudo pronto para usar o LinkedIn Listener!")
            print()
            print("Próximos passos:")
            print("1. Ativar o listener: python scripts/linkedin_toggle.py")
            print("2. Fazer busca manual: python scripts/linkedin_scan.py")
            print("3. Acessar painel: http://localhost:8000")
        else:
            print("⚠️ Sessão não está ativa")
    else:
        print("❌ ERRO ao conectar")
        print(f"Mensagem: {result.get('error', 'Erro desconhecido')}")
        print()
        print("Dicas:")
        print("- Verifique se email e senha estão corretos")
        print("- Certifique-se que o servidor está rodando")
        print("- Tente novamente em alguns minutos se LinkedIn bloqueou")
        
except requests.exceptions.ConnectionError:
    print("❌ ERRO: Não foi possível conectar ao servidor")
    print("Certifique-se que o servidor está rodando: python app.py")
except Exception as e:
    print(f"❌ ERRO: {str(e)}")

print()
print("=" * 50)
