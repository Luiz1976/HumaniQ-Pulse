#!/usr/bin/env python3
"""
LinkedIn Listener - Escuta Ativa e Monitoramento
Monitora discussões profissionais, identifica posts relevantes e gerencia comentários automáticos
USANDO PLAYWRIGHT (navegador automatizado) - Mais confiável que linkedin-api
"""
import time
import re
from datetime import datetime, timedelta
from modules import db, comment_generator, notifications
import os

# NOVO: Usar Playwright em vez de linkedin-api (que está quebrada)
try:
    from modules import linkedin_playwright
    PLAYWRIGHT_AVAILABLE = True
except Exception as e:
    db.log('error', f'LinkedIn Playwright import failed: {str(e)}')
    PLAYWRIGHT_AVAILABLE = False

class LinkedInListener:
    """Gerencia escuta ativa no LinkedIn"""
    
    def __init__(self):
        self.keywords = [
            'nova nr01', 'nova nr 01', 'nr01', 'nr 01', 'nr-01',
            'riscos psicossociais', 'risco psicossocial',
            'saúde mental trabalho', 'saude mental trabalho',
            'mapeamento psicossocial', 'mapeamento riscos'
        ]
        
        self.search_queries = [
            'NR01 riscos psicossociais',
            'mapeamento riscos psicossociais',
            'nova NR01 empresas',
            'saúde mental trabalho NR01',
            'SESMT riscos psicossociais',
            'segurança trabalho psicossocial',
            'RH saúde mental'
        ]
        
        self.comment_gen = comment_generator.CommentGenerator()
        
        # Usar Playwright
        if PLAYWRIGHT_AVAILABLE:
            self.playwright_client = linkedin_playwright.get_linkedin_playwright()
            db.log('info', 'LinkedIn Listener initialized with Playwright')
        else:
            self.playwright_client = None
            db.log('error', 'LinkedIn Playwright not available')
        
        # Configurações de rate limiting (LinkedIn mais permissivo)
        self.config = {
            'delay_between_searches': 600,  # 10 minutos
            'delay_between_comments': 1800,  # 30 minutos
            'max_comments_per_day': 15,  # LinkedIn mais permissivo que Instagram
            'max_posts_per_search': 30,
            'enabled': False,
            'email': '',  # Armazenar email para reconexão
            'email': '',  # Armazenar email para reconexão
            'password': ''  # Armazenar senha criptografada (será implementado)
        }
        
        # State flags
        self.is_scanning = False
        self.logged_in_cached = False
        
        # Carregar configuração do DB
        self._load_config()
        
        # Tentar restaurar sessão
        self._try_restore_session()
    
    def _load_config(self):
        """Carrega configuração do listener do DB"""
        cfg = db.read_config()
        linkedin_cfg = cfg.get('LINKEDIN_LISTENER', {})
        
        if linkedin_cfg:
            self.config.update(linkedin_cfg)
            self.keywords = linkedin_cfg.get('keywords', self.keywords)
            self.search_queries = linkedin_cfg.get('search_queries', self.search_queries)
    
    def _save_config(self):
        """Salva configuração do listener no DB"""
        cfg = db.read_config()
        cfg['LINKEDIN_LISTENER'] = {
            **self.config,
            'keywords': self.keywords,
            'search_queries': self.search_queries
        }
        db.update_config(cfg)
    
    def _try_restore_session(self):
        """Tenta restaurar sessão existente"""
        if not PLAYWRIGHT_AVAILABLE or self.playwright_client is None:
            return
            
        try:
            # Verificar se temos cookies salvos
            if os.path.exists('storage/linkedin_cookies.json'):
                db.log('info', 'Found LinkedIn cookies, verifying session...')
                # Tentar validar sessão (isso pode abrir o navegador)
                is_valid = self.playwright_client.is_logged_in()
                
                if is_valid:
                    self.logged_in_cached = True
                    db.log('info', 'LinkedIn session restored successfully')
                else:
                    self.logged_in_cached = False
                    db.log('warn', 'LinkedIn cookies found but session invalid')
        except Exception as e:
            db.log('error', f'Error restoring LinkedIn session: {str(e)}')
            self.logged_in_cached = False

    def login(self, email, password):
        """Login no LinkedIn via Playwright"""
        if not PLAYWRIGHT_AVAILABLE:
            return False, 'Playwright not available'
        
        # Usar instância isolada para evitar erros de thread
        temp_client = None
        try:
            from modules import linkedin_playwright
            temp_client = linkedin_playwright.LinkedInPlaywright()
            
            db.log('info', f'Attempting LinkedIn login for {email} using Playwright (isolated)')
            
            # Login via Playwright (headless=False para ver e resolver 2FA se necessário)
            success = temp_client.login(email, password, headless=False)
            
            if success:
                db.log('info', f'LinkedIn login successful for {email}')
                self.logged_in_cached = True
                return True, 'login-success'
            else:
                db.log('error', 'LinkedIn login failed')
                return False, 'login-failed'
            
        except Exception as e:
            db.log('error', f'LinkedIn login error: {str(e)}')
            return False, str(e)
        finally:
            if temp_client:
                temp_client.close()
    
    def check_session(self):
        """Verifica se sessão do LinkedIn está ativa via Playwright"""
        if not PLAYWRIGHT_AVAILABLE or self.playwright_client is None:
            return False
        
        try:
            return self.playwright_client.is_logged_in()
        except:
            return False
    
    def _contains_keywords(self, text):
        """Verifica se texto contém palavras-chave"""
        if not text:
            return False, []
        
        text_lower = text.lower()
        found = []
        
        for keyword in self.keywords:
            if keyword.lower() in text_lower:
                found.append(keyword)
        
        return len(found) > 0, found
    
    def _is_competitor(self, post_data):
        """Verifica se post é de concorrente (blacklist)"""
        blacklist = db.get_linkedin_blacklist()
        
        author = post_data.get('author', '').lower()
        text = post_data.get('text', '').lower()
        
        # Verificar autor
        for blocked_user in blacklist.get('users', []):
            if blocked_user.lower() in author:
                return True
        
        # Verificar palavras-chave de concorrentes
        for blocked_keyword in blacklist.get('keywords', []):
            if blocked_keyword.lower() in text:
                return True
        
        return False
    
    def _is_already_processed(self, post_id):
        """Verifica se post já foi processado"""
        monitored = db.get_linkedin_posts()
        
        for post in monitored:
            if post.get('id') == post_id:
                return True
        
        return False
    
    def _save_monitored_post(self, post_data, keywords_found):
        """Salva post monitorado no DB"""
        post_entry = {
            'id': post_data['id'],
            'url': post_data.get('url', ''),
            'author': post_data.get('author', ''),
            'text': post_data.get('text', '')[:500],  # Limitar tamanho
            'keywords_found': keywords_found,
            'is_competitor': False,
            'commented': False,
            'comment_id': None,
            'found_at': datetime.now().isoformat(),
            'commented_at': None
        }
        
        db.save_linkedin_post(post_entry)
        db.log('info', f"Saved LinkedIn post: {post_entry['url']}")
        
        return post_entry
    
    def search_posts(self, query, max_posts=30):
        """
        Busca posts por query
        
        Args:
            query: string de busca
            max_posts: número máximo de posts
            
        Returns:
            lista de posts relevantes
        """
        # Usar Playwright para buscar
        if not PLAYWRIGHT_AVAILABLE or self.playwright_client is None:
            db.log('error', 'Playwright not available')
            return []
        
        try:
            db.log('info', f"Searching LinkedIn: {query}")
            
            # Buscar posts usando Playwright
            results = self.playwright_client.search_posts(query, max_posts)
            
            relevant_posts = []
            
            for post_data in results:
                # Extrair informações do post
                post_urn = post_data.get('urn', '')
                commentary = post_data.get('commentary', {})
                text = commentary.get('text', '') if isinstance(commentary, dict) else str(commentary)
                
                # Obter autor
                author_data = post_data.get('actor', {})
                author_name = author_data.get('name', {}).get('text', 'Unknown') if isinstance(author_data.get('name'), dict) else str(author_data.get('name', 'Unknown'))
                
                # Montar estrutura
                post_obj = {
                    'id': post_urn,
                    'url': f"https://www.linkedin.com/feed/update/{post_urn}/",
                    'author': author_name,
                    'text': text
                }
                
                # Verificar se já foi processado
                if self._is_already_processed(post_obj['id']):
                    continue
                
                # Verificar se contém palavras-chave
                has_keywords, keywords_found = self._contains_keywords(post_obj['text'])
                
                if has_keywords:
                    # Verificar se é concorrente
                    if self._is_competitor(post_obj):
                        db.log('info', f"Skipping LinkedIn competitor post: {post_obj['author']}")
                        continue
                    
                    # Salvar post monitorado
                    post_entry = self._save_monitored_post(post_obj, keywords_found)
                    relevant_posts.append(post_entry)
                    
                    db.log('info', f"Found relevant LinkedIn post: {post_entry['url']} (keywords: {keywords_found})")
            
            return relevant_posts
            
        except Exception as e:
            db.log('error', f"Error searching LinkedIn for '{query}': {str(e)}")
            return []
    
    def scan_recent_posts(self):
        """
        Busca posts recentes em todas as queries configuradas
        Chamado periodicamente pelo scheduler
        """
        if not self.config.get('enabled', False):
            db.log('info', 'LinkedIn listener disabled, skipping scan')
            return
        
        db.log('info', 'Starting LinkedIn recent posts scan')
        self.is_scanning = True
        
        try:
            all_relevant_posts = []
            
            for query in self.search_queries:
                posts = self.search_posts(query, max_posts=self.config['max_posts_per_search'])
                all_relevant_posts.extend(posts)
                
                # Delay entre buscas
                time.sleep(15)
            
            db.log('info', f"LinkedIn scan complete. Found {len(all_relevant_posts)} relevant posts")
            
            # Atualizar métricas
            db.update_linkedin_metrics({
                'event': 'scan_complete',
                'posts_found': len(all_relevant_posts),
                'timestamp': datetime.now().isoformat()
            })
            
            return all_relevant_posts
            
        finally:
            self.is_scanning = False
    
    def process_comment_queue(self):
        """
        Processa fila de comentários pendentes
        Respeita rate limits e delay configurado
        """
        if not self.config.get('enabled', False):
            return
        
        # Verificar limite diário
        today_comments = db.get_linkedin_comments_today()
        max_daily = self.config.get('max_comments_per_day', 15)
        
        if len(today_comments) >= max_daily:
            db.log('info', f"LinkedIn daily comment limit reached ({max_daily})")
            return
        
        # Buscar posts não comentados
        pending_posts = db.get_linkedin_pending_posts()
        
        if not pending_posts:
            db.log('info', 'No pending LinkedIn posts to comment')
            return
        
        # Comentar em até 3 posts por vez
        posts_to_comment = pending_posts[:min(3, max_daily - len(today_comments))]
        
        for post in posts_to_comment:
            success = self._comment_on_post(post)
            
            if success:
                # Delay entre comentários
                delay = self.config.get('delay_between_comments', 1800)
                db.log('info', f"Waiting {delay}s before next LinkedIn comment")
                time.sleep(delay)
            else:
                # Se falhou, esperar mais tempo
                time.sleep(300)  # 5 minutos
    
    def _comment_on_post(self, post_data):
        """
        Comenta em um post específico do LinkedIn
        
        Args:
            post_data: dict com dados do post
            
        Returns:
            bool: sucesso ou falha
        """
        # Garantir que está logado antes de comentar
        try:
            self._ensure_logged_in()
        except Exception as e:
            db.log('error', f'Cannot comment on LinkedIn, not logged in: {str(e)}')
            return False
        
        if self.client is None:
            db.log('error', 'LinkedIn client not initialized')
            return False
        
        try:
            # Gerar comentário personalizado (mais profissional para LinkedIn)
            comment_obj = self.comment_gen.generate(
                post_context={'caption': post_data.get('text', '')},
                keywords_found=post_data.get('keywords_found', [])
            )
            
            comment_text = comment_obj['text']
            
            # Validar comentário
            is_valid, reason = self.comment_gen.validate_comment(comment_text)
            if not is_valid:
                db.log('error', f"Invalid LinkedIn comment: {reason}")
                return False
            
            # Obter post URN
            post_urn = post_data.get('id')
            
            # Postar comentário no LinkedIn
            db.log('info', f"Commenting on LinkedIn post {post_data.get('url')}")
            
            self.client.comment_on_post(
                post_urn=post_urn,
                comment_text=comment_text
            )
            
            # Salvar no histórico
            db.save_linkedin_comment({
                'id': f"linkedin_{int(time.time())}",
                'post_id': post_urn,
                'post_url': post_data.get('url'),
                'comment_text': comment_text,
                'template_used': comment_obj['template_id'],
                'created_at': datetime.now().isoformat(),
                'status': 'success'
            })
            
            # Atualizar post como comentado
            db.mark_linkedin_post_as_commented(post_urn, f"linkedin_{int(time.time())}")
            
            db.log('info', f"LinkedIn comment posted successfully: {comment_text[:50]}...")
            
            # Atualizar métricas
            db.update_linkedin_metrics({
                'event': 'comment_posted',
                'post_id': post_urn,
                'timestamp': datetime.now().isoformat()
            })
            
            # Enviar notificação
            notifications.send_comment_notification({
                'platform': 'LinkedIn',
                'post_url': post_data.get('url'),
                'username': post_data.get('author'),
                'keywords_found': post_data.get('keywords_found', []),
                'comment_text': comment_text,
                'template_used': comment_obj['template_id']
            })
            
            return True
            
        except Exception as e:
            db.log('error', f"Error commenting on LinkedIn post: {str(e)}")
            
            # Salvar erro no histórico
            db.save_linkedin_comment({
                'id': None,
                'post_id': post_data.get('id'),
                'post_url': post_data.get('url'),
                'comment_text': comment_text if 'comment_text' in locals() else '',
                'template_used': None,
                'created_at': datetime.now().isoformat(),
                'status': f'error: {str(e)}'
            })
            
            return False
    
    def toggle(self, enabled=None):
        """Ativa/desativa listener"""
        if enabled is None:
            self.config['enabled'] = not self.config['enabled']
        else:
            self.config['enabled'] = enabled
        
        self._save_config()
        
        status = 'enabled' if self.config['enabled'] else 'disabled'
        db.log('info', f"LinkedIn listener {status}")
        
        return self.config['enabled']
    
    def get_status(self):
        """Retorna status atual do listener"""
        today_comments = db.get_linkedin_comments_today()
        pending_posts = db.get_linkedin_pending_posts()
        
        return {
            'enabled': self.config.get('enabled', False),
            'logged_in': self.logged_in_cached,
            'is_scanning': self.is_scanning,
            'comments_today': len(today_comments),
            'max_comments_per_day': self.config.get('max_comments_per_day', 15),
            'pending_posts': len(pending_posts),
            'total_monitored_posts': len(db.get_linkedin_posts()),
            'total_comments': len(db.get_linkedin_comment_history()),
            'config': self.config,
            'keywords': self.keywords,
            'search_queries': self.search_queries
        }


# Instância global
_linkedin_listener = None

def get_listener():
    """Retorna instância singleton do listener"""
    global _linkedin_listener
    if _linkedin_listener is None:
        _linkedin_listener = LinkedInListener()
    return _linkedin_listener


if __name__ == "__main__":
    # Teste do listener
    listener = LinkedInListener()
    print("LinkedIn Listener initialized")
    print(f"Monitoring {len(listener.search_queries)} search queries")
    print(f"Keywords: {listener.keywords}")
