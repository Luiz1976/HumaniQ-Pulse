#!/usr/bin/env python3
"""
Script para ativar/desativar LinkedIn Listener
"""
import requests

print("LinkedIn Listener - Toggle")
print()

try:
    response = requests.post('http://localhost:8000/api/linkedin/toggle')
    result = response.json()
    
    if result.get('ok'):
        enabled = result.get('enabled')
        if enabled:
            print("✅ LinkedIn Listener ATIVADO")
            print()
            print("O sistema agora irá:")
            print("- Buscar posts a cada 10 minutos")
            print("- Comentar automaticamente em posts relevantes")
            print("- Enviar notificações quando comentar")
        else:
            print("⏸️ LinkedIn Listener DESATIVADO")
    else:
        print(f"❌ Erro: {result.get('error')}")
        
except Exception as e:
    print(f"❌ Erro: {str(e)}")
