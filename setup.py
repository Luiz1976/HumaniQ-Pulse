#!/usr/bin/env python3
"""
Script de Setup Automatico - HumaniQ Pulse Modernizado
Facilita configuracao inicial do projeto
"""
import os
import sys
import subprocess
import shutil

def print_header(text):
    """Imprime cabecalho estilizado"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_python_version():
    """Verifica versao do Python"""
    print("Verificando Python...")
    version = sys.version_info

    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"ERRO: Python 3.8+ necessario. Versao atual: {version.major}.{version.minor}")
        sys.exit(1)

    print(f"OK: Python {version.major}.{version.minor}.{version.micro}")

def install_dependencies():
    """Instala dependencias do requirements.txt"""
    print("\nInstalando dependencias...")

    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'],
                      check=True, capture_output=True)
        print("pip atualizado")

        subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'],
                      check=True)
        print("Dependencias instaladas com sucesso!")

    except subprocess.CalledProcessError as e:
        print(f"ERRO ao instalar dependencias: {e}")
        print("Tente manualmente: pip install -r requirements.txt")
        return False

    return True

def install_playwright():
    """Instala navegadores do Playwright"""
    print("\nInstalando navegadores Playwright...")

    try:
        subprocess.run(['playwright', 'install', 'chromium'],
                      check=True, capture_output=True)
        print("Chromium instalado com sucesso!")

    except subprocess.CalledProcessError:
        print("AVISO: Falha ao instalar Chromium")
        print("Execute manualmente: playwright install chromium")
        return False
    except FileNotFoundError:
        print("AVISO: Playwright nao encontrado")
        print("Execute: pip install playwright && playwright install chromium")
        return False

    return True

def setup_env_file():
    """Cria arquivo .env se nao existir"""
    print("\nConfigurando arquivo .env...")

    if os.path.exists('.env'):
        print("Arquivo .env ja existe")
        overwrite = input("Deseja sobrescrever? (s/n): ").lower()

        if overwrite != 's':
            print("Mantendo .env existente")
            return True

    if os.path.exists('.env.example'):
        shutil.copy('.env.example', '.env')
        print("Arquivo .env criado a partir de .env.example")
    else:
        # Criar .env basico
        with open('.env', 'w') as f:
            f.write("# Supabase Configuration (OPCIONAL)\n")
            f.write("VITE_SUPABASE_URL=\n")
            f.write("VITE_SUPABASE_ANON_KEY=\n\n")
            f.write("# Server Configuration\n")
            f.write("PORT=8000\n")
        print("Arquivo .env criado com template basico")

    print("\nCONFIGURACAO SUPABASE (OPCIONAL):")
    print("1. Acesse: https://supabase.com")
    print("2. Crie um projeto gratuito")
    print("3. Copie URL e ANON_KEY")
    print("4. Edite arquivo .env\n")

    configure_now = input("Deseja configurar Supabase agora? (s/n): ").lower()

    if configure_now == 's':
        url = input("Digite VITE_SUPABASE_URL: ").strip()
        key = input("Digite VITE_SUPABASE_ANON_KEY: ").strip()

        if url and key:
            with open('.env', 'r') as f:
                content = f.read()

            content = content.replace('VITE_SUPABASE_URL=', f'VITE_SUPABASE_URL={url}')
            content = content.replace('VITE_SUPABASE_ANON_KEY=', f'VITE_SUPABASE_ANON_KEY={key}')

            with open('.env', 'w') as f:
                f.write(content)

            print("Supabase configurado!")
        else:
            print("Valores vazios. Configure manualmente depois.")

    return True

def create_storage_dirs():
    """Cria diretorios necessarios"""
    print("\nCriando diretorios...")

    dirs = ['storage', 'storage/posts', 'storage/media', 'assets']

    for dir_path in dirs:
        os.makedirs(dir_path, exist_ok=True)
        print(f"  - {dir_path}/")

    print("Diretorios criados!")

def verify_installation():
    """Verifica se instalacao esta OK"""
    print("\nVerificando instalacao...")

    checks = {
        'Flask': False,
        'instagrapi': False,
        'supabase': False,
        'playwright': False,
        'dotenv': False
    }

    # Verificar imports
    try:
        import flask
        checks['Flask'] = True
    except ImportError:
        pass

    try:
        import instagrapi
        checks['instagrapi'] = True
    except ImportError:
        pass

    try:
        import supabase
        checks['supabase'] = True
    except ImportError:
        pass

    try:
        import playwright
        checks['playwright'] = True
    except ImportError:
        pass

    try:
        import dotenv
        checks['dotenv'] = True
    except ImportError:
        pass

    # Exibir resultados
    all_ok = True
    for lib, status in checks.items():
        symbol = "OK" if status else "ERRO"
        print(f"  {symbol}: {lib}")
        if not status:
            all_ok = False

    return all_ok

def show_next_steps():
    """Exibe proximos passos"""
    print_header("INSTALACAO CONCLUIDA")

    print("Proximos passos:\n")
    print("1. Inicie o servidor:")
    print("   python app.py\n")
    print("2. Acesse o dashboard moderno:")
    print("   http://localhost:8000/dashboard.html\n")
    print("3. Ou a interface legada:")
    print("   http://localhost:8000/index.html\n")
    print("4. Conecte Instagram/LinkedIn e ative os listeners\n")

    print("Recursos uteis:")
    print("  - Guia rapido: INSTALACAO_RAPIDA.md")
    print("  - Guia completo: MODERNIZACAO.md")
    print("  - Guia Instagram: GUIA_RAPIDO.md\n")

def main():
    """Funcao principal"""
    print_header("HUMANIQ PULSE - SETUP AUTOMATICO")

    print("Este script ira:")
    print("  1. Verificar Python 3.8+")
    print("  2. Instalar dependencias")
    print("  3. Instalar navegadores Playwright")
    print("  4. Configurar arquivo .env")
    print("  5. Criar diretorios necessarios")
    print("  6. Verificar instalacao\n")

    proceed = input("Continuar? (s/n): ").lower()

    if proceed != 's':
        print("Setup cancelado.")
        sys.exit(0)

    # Executar passos
    check_python_version()

    if not install_dependencies():
        print("\nERRO: Falha ao instalar dependencias")
        sys.exit(1)

    install_playwright()  # Nao e critico se falhar

    if not setup_env_file():
        print("\nERRO: Falha ao configurar .env")
        sys.exit(1)

    create_storage_dirs()

    if not verify_installation():
        print("\nAVISO: Algumas bibliotecas nao foram instaladas corretamente")
        print("Verifique os erros acima e instale manualmente se necessario")

    show_next_steps()

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup interrompido pelo usuario.")
        sys.exit(0)
    except Exception as e:
        print(f"\nERRO inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
