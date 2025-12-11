#!/usr/bin/env python3
"""
Instagram Listener - Escuta Ativa e Monitoramento
Monitora hashtags, identifica posts relevantes e gerencia comentários automáticos
"""
import time
import re
from datetime import datetime, timedelta
from modules import db, comment_generator, notifications
import os

try:
    from instagrapi import Client
    from instagrapi.exceptions import LoginRequired, PleaseWaitFewMinutes, ClientError
except:
    Client = None

class InstagramListener:
    """Gerencia escuta ativa no Instagram"""
    
    def __init__(self):
        self.keywords = [
            'nova nr01', 'nova nr 01', 'nr01', 'nr 01', 'nr-01',
            'riscos psicossociais', 'risco psicossocial',
            'saúde mental trabalho', 'saude mental trabalho'
        ]
        
        self.hashtags = [
            'NR01', 'novaNR01', 'NR1',
            'riscospsicossociais', 'saudemental', 'saudementalnotrabalho',
            'SST', 'segurancadotrabalho', 'SESMT',
            'RH', 'recursoshumanos', 'gestaodepessoas',
            'climaorganizacional', 'qualidadedevida', 'bemestar'
        ]
        
        self.comment_gen = comment_generator.CommentGenerator()
        
        # Tentar carregar cliente com sessão existente
        self.client = self._initialize_client()
        
        # Configurações de rate limiting
        self.config = {
            'delay_between_searches': 300,  # 5 minutos entre buscas
            'delay_between_comments': 1800,  # 30 minutos entre comentários
            'max_comments_per_day': 10,  # Começar conservador
            'max_posts_per_search': 20,  # Limitar posts por busca
            'retroactive_days': 14,  # Começar com 2 semanas
            'enabled': False
        }
        
        self.is_scanning = False
        
        # Carregar configuração do DB
        self._load_config()
    
    def _initialize_client(self):
        """Inicializa cliente do Instagram carregando sessão existente se disponível"""
        try:
            if Client is None:
                db.log('warn', 'instagrapi not installed')
                return None
            
            from modules import instagram_api
            
            client = instagram_api.get_client()
            
            # Tentar carregar sessão salva
            if instagram_api.load_session(client):
                try:
                    # Verificar se sessão ainda é válida
                    client.get_timeline_feed()
                    db.log('info', 'Instagram session loaded successfully for listener')
                    return client
                except LoginRequired:
                    db.log('warn', 'Instagram session expired, need new login')
                    return None
                except Exception as e:
                    db.log('warn', f'Instagram session validation failed: {str(e)}')
                    return None
            else:
                db.log('info', 'No Instagram session found, waiting for login')
                return None
                
        except Exception as e:
            db.log('error', f'Error initializing Instagram client: {str(e)}')
            return None
    
    def _load_config(self):
        """Carrega configuração do listener do DB"""
        cfg = db.read_config()
        listener_cfg = cfg.get('LISTENER', {})
        
        if listener_cfg:
            self.config.update(listener_cfg)
            self.keywords = listener_cfg.get('keywords', self.keywords)
            self.hashtags = listener_cfg.get('hashtags', self.hashtags)
    
    def _save_config(self):
        """Salva configuração do listener no DB"""
        cfg = db.read_config()
        cfg['LISTENER'] = {
            **self.config,
            'keywords': self.keywords,
            'hashtags': self.hashtags
        }
        db.update_config(cfg)
    
    def _get_client(self):
        """Obtém cliente Instagram autenticado, recarregando sessão se necessário"""
        # Se já temos um cliente válido, retornar
        if self.client:
            return self.client
        
        # Tentar reinicializar com sessão salva
        self.client = self._initialize_client()
        
        if not self.client:
            db.log('error', 'Instagram not logged in. Please login first.')
            return None
        
        return self.client
    
    def _ensure_logged_in(self):
        """Garante que está logado antes de operações críticas"""
        if self.client is None:
            # Tentar recarregar sessão
            self.client = self._initialize_client()
            
            if self.client is None:
                raise Exception("Instagram not logged in. Please login via /api/instagram-login")
        
        # Verificar se sessão ainda é válida
        try:
            self.client.get_timeline_feed()
            return True
        except LoginRequired:
            db.log('warn', 'Instagram session expired during operation')
            # Tentar recarregar
            self.client = self._initialize_client()
            if self.client is None:
                raise Exception("Instagram session expired. Please login again.")
            return True
        except Exception as e:
            db.log('error', f'Instagram session check failed: {str(e)}')
            raise Exception(f"Instagram error: {str(e)}")
    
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
        blacklist = db.get_blacklist()
        
        username = post_data.get('username', '').lower()
        caption = post_data.get('caption', '').lower()
        
        # Verificar username
        for blocked_user in blacklist.get('usernames', []):
            if blocked_user.lower() in username:
                return True
        
        # Verificar palavras-chave de concorrentes
        for blocked_keyword in blacklist.get('keywords', []):
            if blocked_keyword.lower() in caption:
                return True
        
        return False
    
    def _is_already_processed(self, post_id):
        """Verifica se post já foi processado"""
        monitored = db.get_monitored_posts()
        
        for post in monitored:
            if post.get('id') == post_id:
                return True
        
        return False
    
    def _save_monitored_post(self, post_data, keywords_found):
        """Salva post monitorado no DB"""
        post_entry = {
            'id': post_data['id'],
            'shortcode': post_data.get('code', ''),
            'url': f"https://instagram.com/p/{post_data.get('code', '')}",
            'username': post_data.get('user', {}).get('username', ''),
            'caption': post_data.get('caption_text', '')[:500],  # Limitar tamanho
            'keywords_found': keywords_found,
            'is_competitor': False,
            'commented': False,
            'comment_id': None,
            'found_at': datetime.now().isoformat(),
            'commented_at': None
        }
        
        db.save_monitored_post(post_entry)
        db.log('info', f"Saved monitored post: {post_entry['url']}")
        
        return post_entry
    
    def search_hashtag(self, hashtag, max_posts=20):
        """
        Busca posts por hashtag
        
        Args:
            hashtag: hashtag sem #
            max_posts: número máximo de posts
            
        Returns:
            lista de posts relevantes
        """
        # Garantir que está logado antes de buscar
        try:
            self._ensure_logged_in()
        except Exception as e:
            db.log('error', f'Cannot search hashtag, not logged in: {str(e)}')
            return []
        
        client = self._get_client()
        if not client:
            return []
        
        try:
            db.log('info', f"Searching hashtag: #{hashtag}")
            
            # Buscar posts recentes da hashtag
            medias = client.hashtag_medias_recent(hashtag, amount=max_posts)
            
            relevant_posts = []
            
            for media in medias:
                # Converter para dict
                post_data = {
                    'id': str(media.pk),
                    'code': media.code,
                    'caption_text': media.caption_text if media.caption_text else '',
                    'user': {
                        'username': media.user.username if media.user else ''
                    },
                    'taken_at': media.taken_at.isoformat() if media.taken_at else None
                }
                
                # Verificar se já foi processado
                if self._is_already_processed(post_data['id']):
                    continue
                
                # Verificar se contém palavras-chave
                has_keywords, keywords_found = self._contains_keywords(post_data['caption_text'])
                
                if has_keywords:
                    # Verificar se é concorrente
                    if self._is_competitor(post_data):
                        db.log('info', f"Skipping competitor post: {post_data['user']['username']}")
                        continue
                    
                    # Salvar post monitorado
                    post_entry = self._save_monitored_post(post_data, keywords_found)
                    relevant_posts.append(post_entry)
                    
                    db.log('info', f"Found relevant post: {post_entry['url']} (keywords: {keywords_found})")
            
            return relevant_posts
            
        except PleaseWaitFewMinutes as e:
            db.log('warn', f"Instagram rate limit on hashtag search: {str(e)}")
            return []
        except Exception as e:
            db.log('error', f"Error searching hashtag #{hashtag}: {str(e)}")
            return []
    
    def scan_recent_posts(self):
        """
        Busca posts recentes em todas as hashtags configuradas
        Chamado periodicamente pelo scheduler
        """
        if not self.config.get('enabled', False):
            db.log('info', 'Listener disabled, skipping scan')
            return
        
        # Set scanning state
        self.is_scanning = True
        
        try:
            db.log('info', 'Starting recent posts scan')
            
            all_relevant_posts = []
            
            for hashtag in self.hashtags:
                posts = self.search_hashtag(hashtag, max_posts=self.config['max_posts_per_search'])
                all_relevant_posts.extend(posts)
                
                # Delay entre buscas para evitar rate limit
                time.sleep(10)
            
            db.log('info', f"Scan complete. Found {len(all_relevant_posts)} relevant posts")
            
            # Atualizar métricas
            db.update_listener_metrics({
                'event': 'scan_complete',
                'posts_found': len(all_relevant_posts),
                'timestamp': datetime.now().isoformat()
            })
            
            return all_relevant_posts
        finally:
            self.is_scanning = False
    
    def scan_retroactive(self, days=14):
        """
        Varredura retroativa de posts antigos
        ATENÇÃO: Pode levar muito tempo devido a rate limits
        
        Args:
            days: número de dias para varrer (padrão: 14)
        """
        if not self.config.get('enabled', False):
            db.log('info', 'Listener disabled, skipping retroactive scan')
            return
        
        db.log('info', f"Starting retroactive scan for last {days} days")
        
        # Implementação incremental para evitar bloqueios
        # Busca apenas algumas hashtags por vez
        
        hashtags_to_scan = self.hashtags[:3]  # Apenas 3 hashtags por vez
        
        for hashtag in hashtags_to_scan:
            db.log('info', f"Retroactive scan: #{hashtag}")
            
            # Buscar mais posts (até 50)
            posts = self.search_hashtag(hashtag, max_posts=50)
            
            # Delay longo entre hashtags
            time.sleep(60)  # 1 minuto
        
        db.log('info', 'Retroactive scan batch complete')
    
    def scan_retroactive_incremental(self):
        """
        Varredura retroativa incremental (chamada pelo scheduler)
        Processa pequenos lotes para evitar rate limits
        """
        days = self.config.get('retroactive_days', 14)
        self.scan_retroactive(days=days)
    
    def process_comment_queue(self):
        """
        Processa fila de comentários pendentes
        Respeita rate limits e delay configurado
        """
        if not self.config.get('enabled', False):
            return
        
        # Verificar limite diário
        today_comments = db.get_comments_today()
        max_daily = self.config.get('max_comments_per_day', 10)
        
        if len(today_comments) >= max_daily:
            db.log('info', f"Daily comment limit reached ({max_daily})")
            return
        
        # Buscar posts não comentados
        pending_posts = db.get_pending_posts()
        
        if not pending_posts:
            db.log('info', 'No pending posts to comment')
            return
        
        # Comentar em até 3 posts por vez
        posts_to_comment = pending_posts[:min(3, max_daily - len(today_comments))]
        
        for post in posts_to_comment:
            success = self._comment_on_post(post)
            
            if success:
                # Delay entre comentários
                delay = self.config.get('delay_between_comments', 1800)
                db.log('info', f"Waiting {delay}s before next comment")
                time.sleep(delay)
            else:
                # Se falhou, esperar mais tempo
                time.sleep(300)  # 5 minutos
    
    def _comment_on_post(self, post_data):
        """
        Comenta em um post específico
        
        Args:
            post_data: dict com dados do post
            
        Returns:
            bool: sucesso ou falha
        """
        # Garantir que está logado antes de comentar
        try:
            self._ensure_logged_in()
        except Exception as e:
            db.log('error', f'Cannot comment, not logged in: {str(e)}')
            return False
        
        client = self._get_client()
        if not client:
            return False
        
        try:
            # Gerar comentário personalizado
            comment_obj = self.comment_gen.generate(
                post_context={'caption': post_data.get('caption', '')},
                keywords_found=post_data.get('keywords_found', [])
            )
            
            comment_text = comment_obj['text']
            
            # Validar comentário
            is_valid, reason = self.comment_gen.validate_comment(comment_text)
            if not is_valid:
                db.log('error', f"Invalid comment: {reason}")
                return False
            
            # Obter media_id do post
            media_id = post_data.get('id')
            
            # Postar comentário
            db.log('info', f"Commenting on post {post_data.get('url')}")
            
            comment = client.media_comment(media_id, comment_text)
            
            # Salvar no histórico
            db.save_comment_history({
                'id': str(comment.pk),
                'post_id': media_id,
                'post_url': post_data.get('url'),
                'comment_text': comment_text,
                'template_used': comment_obj['template_id'],
                'created_at': datetime.now().isoformat(),
                'status': 'success'
            })
            
            # Atualizar post como comentado
            db.mark_post_as_commented(media_id, str(comment.pk))
            
            db.log('info', f"Comment posted successfully: {comment_text[:50]}...")
            
            # Atualizar métricas
            db.update_listener_metrics({
                'event': 'comment_posted',
                'post_id': media_id,
                'timestamp': datetime.now().isoformat()
            })
            
            # Enviar notificação
            notifications.send_comment_notification({
                'post_url': post_data.get('url'),
                'username': post_data.get('username'),
                'keywords_found': post_data.get('keywords_found', []),
                'comment_text': comment_text,
                'template_used': comment_obj['template_id']
            })
            
            return True
            
        except PleaseWaitFewMinutes as e:
            db.log('warn', f"Instagram rate limit on comment: {str(e)}")
            return False
        except Exception as e:
            db.log('error', f"Error commenting on post: {str(e)}")
            
            # Salvar erro no histórico
            db.save_comment_history({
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
        db.log('info', f"Instagram listener {status}")
        
        return self.config['enabled']
    
    def get_status(self):
        """Retorna status atual do listener"""
        today_comments = db.get_comments_today()
        pending_posts = db.get_pending_posts()
        
        return {
            'enabled': self.config.get('enabled', False),
            'is_scanning': getattr(self, 'is_scanning', False),
            'comments_today': len(today_comments),
            'max_comments_per_day': self.config.get('max_comments_per_day', 10),
            'pending_posts': len(pending_posts),
            'total_monitored_posts': len(db.get_monitored_posts()),
            'total_comments': len(db.get_comment_history()),
            'config': self.config,
            'keywords': self.keywords,
            'hashtags': self.hashtags
        }


# Instância global
_listener = None

def get_listener():
    """Retorna instância singleton do listener"""
    global _listener
    if _listener is None:
        _listener = InstagramListener()
    return _listener


if __name__ == "__main__":
    # Teste do listener
    listener = InstagramListener()
    print("Instagram Listener initialized")
    print(f"Monitoring {len(listener.hashtags)} hashtags")
    print(f"Keywords: {listener.keywords}")
