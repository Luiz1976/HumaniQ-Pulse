from modules import generator
import json

print("\n--- TESTE GERADOR DE CONTEÚDO (PNL & IMAGENS FIXAS) ---\n")
content = generator.generate_content()

print(f"TITLE/HOOK: {content['title']}")
print(f"IMAGE USED: {content['image']}")
print("-" * 20)
print("FULL TEXT:\n")
print(content['text'])
print("-" * 20)
