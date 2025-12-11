#!/usr/bin/env python3
"""Fix linkedin_listener.py - renomear _initialize_client para _load_config"""

with open('modules/linkedin_listener.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Substituir _initialize_client por _load_config
content = content.replace('def _initialize_client(self):', 'def _load_config(self):')

with open('modules/linkedin_listener.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Método renomeado de _initialize_client para _load_config")
