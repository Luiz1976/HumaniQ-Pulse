#!/usr/bin/env python3
"""Teste rápido do Playwright"""
from modules.linkedin_playwright import get_linkedin_playwright

print("Testando LinkedIn Playwright...")
print()

try:
    lp = get_linkedin_playwright()
    print("✅ Playwright inicializado")
    
    # Tentar apenas inicializar o navegador
    lp._init_browser(headless=True)
    print("✅ Navegador Chromium OK")
    
    lp.close()
    print("✅ Navegador fechado")
    print()
    print("🎉 Tudo funcionando! Pode usar o botão 'Conectar LinkedIn'")
    
except Exception as e:
    print(f"❌ Erro: {type(e).__name__}")
    print(f"Mensagem: {str(e)}")
    print()
    print("💡 Isso significa que os navegadores não estão instalados corretamente.")
    print("Executar: playwright install chromium")
