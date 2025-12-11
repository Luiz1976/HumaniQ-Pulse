#!/usr/bin/env python3
"""
Script para fazer busca manual de posts no LinkedIn
"""
import requests

print("LinkedIn - Busca Manual de Posts")
print()

try:
    print("Iniciando busca...")
    response = requests.post('http://localhost:8000/api/linkedin/scan-now')
    result = response.json()
    
    if result.get('ok'):
        print("✅ " + result.get('message'))
        print()
        print("A busca está sendo executada em segundo plano.")
        print("Aguarde 1-2 minutos e execute:")
        print()
        print("  python scripts/linkedin_status.py")
        print()
        print("Para ver os posts encontrados.")
    else:
        print(f"❌ Erro: {result.get('error')}")
        
except Exception as e:
    print(f"❌ Erro: {str(e)}")
