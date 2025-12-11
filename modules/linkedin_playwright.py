#!/usr/bin/env python3
"""
LinkedIn Playwright - Automação via Navegador
Substitui linkedin-api quebrada por automação confiável
"""
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import json
import os
import time
from modules import db

COOKIES_FILE = 'storage/linkedin_cookies.json'

class LinkedInPlaywright:
    """Classe para automação do LinkedIn via navegador"""
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.playwright = None
        
    def _init_browser(self, headless=True):
        """Inicializa navegador Playwright"""
        if self.browser is not None:
            return
        
        try:
            self.playwright = sync_playwright().start()
            self.browser = self.playwright.chromium.launch(
                headless=headless,
                args=['--no-sandbox', '--disable-blink-features=AutomationControlled']
            )
            
            # Criar contexto com cookies salvos (se existirem)
            context_options = {
                'viewport': {'width': 1280, 'height': 720},
                'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            if os.path.exists(COOKIES_FILE):
                try:
                    with open(COOKIES_FILE, 'r') as f:
                        cookies = json.load(f)
                    self.context = self.browser.new_context(**context_options)
                    self.context.add_cookies(cookies)
                    db.log('info', 'LinkedIn cookies loaded successfully')
                except Exception as e:
                    db.log('warn', f'Failed to load cookies: {str(e)}')
                    self.context = self.browser.new_context(**context_options)
            else:
                self.context = self.browser.new_context(**context_options)
            
            self.page = self.context.new_page()
            
        except Exception as e:
            db.log('error', f'Failed to initialize browser: {str(e)}')
            raise
    
    def login(self, email, password, headless=False):
        """
        Login no LinkedIn via navegador
        
        Args:
            email: Email do LinkedIn
            password: Senha
            headless: Se True, navegador invisível. False para ver login (útil para 2FA)
        
        Returns:
            True se sucesso, False se falhou
        """
        try:
            db.log('info', f'Starting LinkedIn login for {email} (headless={headless})')
            
            # Inicializar navegador (visível para login)
            self._init_browser(headless=headless)
            
            # Ir para página de login
            self.page.goto('https://www.linkedin.com/login', timeout=30000)
            self.page.wait_for_load_state('networkidle', timeout=15000)
            
            # Preencher email
            self.page.fill('#username', email)
            time.sleep(0.5)
            
            # Preencher senha
            self.page.fill('#password', password)
            time.sleep(0.5)
            
            # Clicar em login
            self.page.click('button[type="submit"]')
            
            # Aguardar navegação (ou verificação 2FA)
            time.sleep(3)
            self.page.wait_for_load_state('networkidle', timeout=30000)
            
            # Verificar se logou com sucesso
            current_url = self.page.url
            
            if 'feed' in current_url or 'mynetwork' in current_url or 'checkpoint' in current_url:
                # Logado com sucesso (ou precisa verificação 2FA)
                
                if 'checkpoint' in current_url:
                    db.log('warn', 'LinkedIn requesting verification (2FA/Captcha)')
                    if headless:
                        db.log('error', 'Cannot complete verification in headless mode')
                        return False
                    else:
                        db.log('info', 'Waiting for user to complete verification...')
                        # Aguardar usuário completar verificação (até 2 minutos)
                        for _ in range(24):  # 24 * 5s = 2min
                            time.sleep(5)
                            if 'feed' in self.page.url or 'mynetwork' in self.page.url:
                                break
                
                # Salvar cookies
                cookies = self.context.cookies()
                os.makedirs('storage', exist_ok=True)
                with open(COOKIES_FILE, 'w') as f:
                    json.dump(cookies, f)
                
                db.log('info', 'LinkedIn login successful, cookies saved')
                return True
            else:
                db.log('error', f'LinkedIn login failed - URL: {current_url}')
                return False
                
        except PlaywrightTimeout as e:
            db.log('error', f'LinkedIn login timeout: {str(e)}')
            return False
        except Exception as e:
            db.log('error', f'LinkedIn login error: {str(e)}')
            return False
    
    def is_logged_in(self):
        """
        Verifica se está logado no LinkedIn
        
        Returns:
            True se logado, False se não
        """
        try:
            if not os.path.exists(COOKIES_FILE):
                return False
            
            # Inicializar navegador headless
            self._init_browser(headless=True)
            
            # Tentar acessar feed
            self.page.goto('https://www.linkedin.com/feed/', timeout=15000)
            self.page.wait_for_load_state('networkidle', timeout=10000)
            
            # Se estiver no feed, está logado
            if 'feed' in self.page.url:
                db.log('info', 'LinkedIn session is valid')
                return True
            else:
                db.log('warn', 'LinkedIn session expired or invalid')
                return False
                
        except Exception as e:
            db.log('error', f'Error checking LinkedIn session: {str(e)}')
            return False
    
    def search_posts(self, keyword, max_posts=10):
        """
        Busca posts no LinkedIn por keyword
        
        Args:
            keyword: Palavra-chave para buscar
            max_posts: Número máximo de posts
        
        Returns:
            Lista de dicts com posts encontrados
        """
        try:
            if not self.is_logged_in():
                db.log('error', 'Not logged in to LinkedIn')
                return []
            
            db.log('info', f'Searching LinkedIn for: {keyword}')
            
            # Ir para busca de conteúdo
            search_url = f'https://www.linkedin.com/search/results/content/?keywords={keyword.replace(" ", "%20")}&sortBy=date-posted'
            self.page.goto(search_url, timeout=30000)
            self.page.wait_for_load_state('networkidle', timeout=15000)
            
            # Scroll para carregar mais posts
            for _ in range(3):
                self.page.evaluate('window.scrollBy(0, window.innerHeight)')
                time.sleep(1)
            
            # Aguardar posts carregarem
            try:
                self.page.wait_for_selector('.feed-shared-update-v2', timeout=10000)
            except PlaywrightTimeout:
                db.log('warn', 'No posts found or timeout waiting for posts')
                return []
            
            # Extrair posts
            posts = []
            post_elements = self.page.query_selector_all('.feed-shared-update-v2')
            
            for i, post_el in enumerate(post_elements[:max_posts]):
                try:
                    # Extrair texto do post
                    text_el = post_el.query_selector('.feed-shared-text')
                    text = text_el.inner_text() if text_el else ''
                    
                    # Extrair autor
                    author_el = post_el.query_selector('.feed-shared-actor__name')
                    author = author_el.inner_text() if author_el else 'Unknown'
                    
                    # Extrair link do post
                    link_el = post_el.query_selector('a.app-aware-link')
                    link = link_el.get_attribute('href') if link_el else ''
                    if link and not link.startswith('https'):
                        link = 'https://www.linkedin.com' + link
                    
                    # Criar ID único
                    post_id = f'linkedin_playwright_{int(time.time())}_{i}'
                    
                    posts.append({
                        'id': post_id,
                        'author': author.strip(),
                        'text': text.strip()[:1000],  # Limitar tamanho
                        'url': link,
                        'platform': 'linkedin',
                        'found_at': time.time()
                    })
                    
                except Exception as e:
                    db.log('warn', f'Error extracting post {i}: {str(e)}')
                    continue
            
            db.log('info', f'Found {len(posts)} posts on LinkedIn')
            return posts
            
        except Exception as e:
            db.log('error', f'LinkedIn search error: {str(e)}')
            return []
    
    def comment_on_post(self, post_url, comment_text):
        """
        Comenta em um post do LinkedIn
        
        Args:
            post_url: URL do post
            comment_text: Texto do comentário
        
        Returns:
            True se sucesso, False se falhou
        """
        try:
            if not self.is_logged_in():
                db.log('error', 'Not logged in to LinkedIn')
                return False
            
            db.log('info', f'Commenting on LinkedIn post: {post_url}')
            
            # Ir para o post
            self.page.goto(post_url, timeout=30000)
            self.page.wait_for_load_state('networkidle', timeout=15000)
            
            time.sleep(2)
            
            # Tentar clicar no botão "Comment" se existir
            try:
                comment_button = self.page.query_selector('button.comment-button, button[aria-label*="Comment"]')
                if comment_button and comment_button.is_visible():
                    comment_button.click()
                    time.sleep(1)
            except:
                pass
            
            # Encontrar campo de comentário
            comment_box = self.page.query_selector('.ql-editor, [contenteditable="true"]')
            if not comment_box:
                db.log('error', 'Comment box not found')
                return False
            
            # Scroll até o campo
            comment_box.scroll_into_view_if_needed()
            time.sleep(0.5)
            
            # Clicar e escrever comentário
            comment_box.click()
            time.sleep(0.5)
            comment_box.fill(comment_text)
            time.sleep(1)
            
            # Encontrar botão de postar
            post_button = self.page.query_selector('button.comments-comment-box__submit-button, button[aria-label*="Post"]')
            if not post_button:
                db.log('error', 'Post button not found')
                return False
            
            # Clicar em postar
            post_button.click()
            time.sleep(3)
            
            db.log('info', 'Comment posted successfully on LinkedIn')
            return True
            
        except Exception as e:
            db.log('error', f'LinkedIn comment error: {str(e)}')
            return False
    
    def close(self):
        """Fecha navegador"""
        try:
            if self.page:
                self.page.close()
            if self.context:
                self.context.close()
            if self.browser:
                self.browser.close()
            if self.playwright:
                self.playwright.stop()
            
            self.page = None
            self.context = None
            self.browser = None
            self.playwright = None
            
        except Exception as e:
            db.log('warn', f'Error closing browser: {str(e)}')


# Instância global
_linkedin_playwright = None

def get_linkedin_playwright():
    """Retorna instância singleton"""
    global _linkedin_playwright
    if _linkedin_playwright is None:
        _linkedin_playwright = LinkedInPlaywright()
    return _linkedin_playwright


if __name__ == "__main__":
    # Teste
    lp = LinkedInPlaywright()
    print("LinkedIn Playwright initialized")
    print("Ready to use!")
