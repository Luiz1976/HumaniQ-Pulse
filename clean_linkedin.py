#!/usr/bin/env python3
"""Remove métodos obsoletos do linkedin_listener.py"""

with open('modules/linkedin_listener.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Manter linhas 0-65 e 150 em diante (linhas são 0-indexed, então 66-149 serão removidas)
new_content = lines[:66] + lines[150:]

with open('modules/linkedin_listener.py', 'w', encoding='utf-8') as f:
    f.writelines(new_content)

print("✅ Métodos obsoletos removidos!")
print(f"Removidas {150-66} linhas")
print("Linhas deletadas: 66-149 (_initialize_client, _save_session, _ensure_logged_in)")
