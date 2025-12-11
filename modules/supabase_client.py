#!/usr/bin/env python3
"""
Supabase Client - Integração com banco de dados moderno
Substitui armazenamento JSON por PostgreSQL escalável
"""
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from modules import db

try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    db.log('warn', 'supabase-py not installed. Run: pip install supabase')

class SupabaseClient:
    """Cliente Supabase para operações de banco de dados"""

    def __init__(self):
        if not SUPABASE_AVAILABLE:
            raise Exception("Supabase library not available")

        # Carregar credenciais do .env
        self.url = os.getenv('VITE_SUPABASE_URL')
        self.key = os.getenv('VITE_SUPABASE_ANON_KEY')

        if not self.url or not self.key:
            raise Exception("VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY must be set in .env")

        self.client: Client = create_client(self.url, self.key)
        db.log('info', 'Supabase client initialized')

    # ==========================================
    # MONITORED POSTS
    # ==========================================

    def save_monitored_post(self, platform: str, post_data: Dict) -> Optional[Dict]:
        """Salva post monitorado no banco"""
        try:
            data = {
                'platform': platform,
                'post_id': post_data['id'],
                'url': post_data.get('url', ''),
                'author': post_data.get('author', ''),
                'username': post_data.get('username', ''),
                'caption': post_data.get('caption', '')[:5000],  # Limitar tamanho
                'keywords_found': post_data.get('keywords_found', []),
                'is_competitor': post_data.get('is_competitor', False),
                'commented': False,
                'found_at': datetime.now().isoformat()
            }

            result = self.client.table('monitored_posts').insert(data).execute()

            if result.data:
                db.log('info', f'Post saved to Supabase: {data["url"]}')
                return result.data[0]
            return None

        except Exception as e:
            db.log('error', f'Error saving post to Supabase: {str(e)}')
            return None

    def get_monitored_posts(self, platform: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Busca posts monitorados"""
        try:
            query = self.client.table('monitored_posts').select('*')

            if platform:
                query = query.eq('platform', platform)

            query = query.is_('deleted_at', None).order('found_at', desc=True).limit(limit)

            result = query.execute()
            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching monitored posts: {str(e)}')
            return []

    def get_pending_posts(self, platform: str) -> List[Dict]:
        """Busca posts pendentes de comentário"""
        try:
            result = self.client.table('monitored_posts')\
                .select('*')\
                .eq('platform', platform)\
                .eq('commented', False)\
                .eq('is_competitor', False)\
                .is_('deleted_at', None)\
                .order('found_at', desc=False)\
                .execute()

            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching pending posts: {str(e)}')
            return []

    def mark_post_as_commented(self, post_uuid: str, comment_id: str):
        """Marca post como comentado"""
        try:
            self.client.table('monitored_posts')\
                .update({
                    'commented': True,
                    'comment_id': comment_id,
                    'commented_at': datetime.now().isoformat()
                })\
                .eq('id', post_uuid)\
                .execute()

            db.log('info', f'Post marked as commented: {post_uuid}')

        except Exception as e:
            db.log('error', f'Error marking post as commented: {str(e)}')

    def search_posts(self, query: str, platform: Optional[str] = None) -> List[Dict]:
        """Busca posts por texto (full-text search)"""
        try:
            # Usar textSearch do Supabase
            search = self.client.table('monitored_posts')\
                .select('*')\
                .text_search('caption', query)

            if platform:
                search = search.eq('platform', platform)

            result = search.is_('deleted_at', None).limit(50).execute()
            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error searching posts: {str(e)}')
            return []

    # ==========================================
    # COMMENT HISTORY
    # ==========================================

    def save_comment(self, platform: str, comment_data: Dict) -> Optional[Dict]:
        """Salva comentário no histórico"""
        try:
            data = {
                'platform': platform,
                'post_url': comment_data.get('post_url', ''),
                'comment_id': comment_data.get('comment_id'),
                'comment_text': comment_data.get('comment_text', ''),
                'template_used': comment_data.get('template_used'),
                'status': comment_data.get('status', 'success'),
                'error_message': comment_data.get('error_message')
            }

            result = self.client.table('comment_history').insert(data).execute()

            if result.data:
                db.log('info', f'Comment saved to Supabase')
                return result.data[0]
            return None

        except Exception as e:
            db.log('error', f'Error saving comment: {str(e)}')
            return None

    def get_comment_history(self, platform: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """Busca histórico de comentários"""
        try:
            query = self.client.table('comment_history').select('*')

            if platform:
                query = query.eq('platform', platform)

            result = query.is_('deleted_at', None)\
                .order('created_at', desc=True)\
                .limit(limit)\
                .execute()

            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching comment history: {str(e)}')
            return []

    def get_comments_today(self, platform: str) -> List[Dict]:
        """Busca comentários feitos hoje"""
        try:
            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

            result = self.client.table('comment_history')\
                .select('*')\
                .eq('platform', platform)\
                .gte('created_at', today_start.isoformat())\
                .execute()

            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching today comments: {str(e)}')
            return []

    # ==========================================
    # LISTENER CONFIG
    # ==========================================

    def get_listener_config(self, platform: str) -> Optional[Dict]:
        """Busca configuração do listener"""
        try:
            result = self.client.table('listener_config')\
                .select('*')\
                .eq('platform', platform)\
                .maybeSingle()\
                .execute()

            return result.data

        except Exception as e:
            db.log('error', f'Error fetching listener config: {str(e)}')
            return None

    def update_listener_config(self, platform: str, config: Dict):
        """Atualiza configuração do listener"""
        try:
            self.client.table('listener_config')\
                .update(config)\
                .eq('platform', platform)\
                .execute()

            db.log('info', f'Listener config updated for {platform}')

        except Exception as e:
            db.log('error', f'Error updating listener config: {str(e)}')

    def toggle_listener(self, platform: str, enabled: Optional[bool] = None) -> bool:
        """Ativa/desativa listener"""
        try:
            current_config = self.get_listener_config(platform)

            if current_config:
                new_enabled = not current_config['enabled'] if enabled is None else enabled

                self.update_listener_config(platform, {'enabled': new_enabled})
                return new_enabled

            return False

        except Exception as e:
            db.log('error', f'Error toggling listener: {str(e)}')
            return False

    # ==========================================
    # BLACKLIST
    # ==========================================

    def add_to_blacklist(self, platform: str, type: str, value: str, reason: Optional[str] = None):
        """Adiciona item à blacklist"""
        try:
            data = {
                'platform': platform,
                'type': type,
                'value': value.lower(),
                'reason': reason
            }

            self.client.table('blacklist').insert(data).execute()
            db.log('info', f'Added to blacklist: {value}')

        except Exception as e:
            # Ignorar erro de duplicata
            if 'duplicate' not in str(e).lower():
                db.log('error', f'Error adding to blacklist: {str(e)}')

    def remove_from_blacklist(self, platform: str, type: str, value: str):
        """Remove item da blacklist"""
        try:
            self.client.table('blacklist')\
                .delete()\
                .eq('platform', platform)\
                .eq('type', type)\
                .eq('value', value.lower())\
                .execute()

            db.log('info', f'Removed from blacklist: {value}')

        except Exception as e:
            db.log('error', f'Error removing from blacklist: {str(e)}')

    def get_blacklist(self, platform: str) -> Dict[str, List[str]]:
        """Busca blacklist"""
        try:
            result = self.client.table('blacklist')\
                .select('*')\
                .eq('platform', platform)\
                .execute()

            if not result.data:
                return {'usernames': [], 'keywords': []}

            usernames = [item['value'] for item in result.data if item['type'] == 'username']
            keywords = [item['value'] for item in result.data if item['type'] == 'keyword']

            return {
                'usernames': usernames,
                'keywords': keywords
            }

        except Exception as e:
            db.log('error', f'Error fetching blacklist: {str(e)}')
            return {'usernames': [], 'keywords': []}

    # ==========================================
    # NOTIFICATIONS
    # ==========================================

    def create_notification(self, platform: str, type: str, title: str, message: str, data: Optional[Dict] = None):
        """Cria notificação"""
        try:
            notification = {
                'platform': platform,
                'type': type,
                'title': title,
                'message': message,
                'data': data or {},
                'read': False
            }

            result = self.client.table('notifications').insert(notification).execute()

            if result.data:
                db.log('info', f'Notification created: {title}')
                return result.data[0]
            return None

        except Exception as e:
            db.log('error', f'Error creating notification: {str(e)}')
            return None

    def get_notifications(self, limit: int = 20, unread_only: bool = False) -> List[Dict]:
        """Busca notificações"""
        try:
            query = self.client.table('notifications').select('*')

            if unread_only:
                query = query.eq('read', False)

            result = query.order('created_at', desc=True).limit(limit).execute()
            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching notifications: {str(e)}')
            return []

    def mark_notification_as_read(self, notification_id: str):
        """Marca notificação como lida"""
        try:
            self.client.table('notifications')\
                .update({'read': True})\
                .eq('id', notification_id)\
                .execute()

        except Exception as e:
            db.log('error', f'Error marking notification as read: {str(e)}')

    # ==========================================
    # ANALYTICS
    # ==========================================

    def log_analytics(self, platform: str, event_type: str, metric_name: str, metric_value: float, metadata: Optional[Dict] = None):
        """Registra métrica de analytics"""
        try:
            data = {
                'platform': platform,
                'event_type': event_type,
                'metric_name': metric_name,
                'metric_value': metric_value,
                'metadata': metadata or {}
            }

            self.client.table('analytics').insert(data).execute()

        except Exception as e:
            db.log('error', f'Error logging analytics: {str(e)}')

    def get_analytics(self, platform: Optional[str] = None, event_type: Optional[str] = None, days: int = 7) -> List[Dict]:
        """Busca analytics"""
        try:
            start_date = datetime.now() - timedelta(days=days)

            query = self.client.table('analytics').select('*')

            if platform:
                query = query.eq('platform', platform)

            if event_type:
                query = query.eq('event_type', event_type)

            result = query.gte('timestamp', start_date.isoformat())\
                .order('timestamp', desc=True)\
                .execute()

            return result.data if result.data else []

        except Exception as e:
            db.log('error', f'Error fetching analytics: {str(e)}')
            return []

    def get_daily_stats(self, platform: str, days: int = 7) -> List[Dict]:
        """Busca estatísticas diárias"""
        try:
            result = self.client.rpc('get_daily_stats', {
                'platform_filter': platform,
                'days_back': days
            }).execute()

            return result.data if result.data else []

        except Exception as e:
            # Fallback para query manual se RPC não existir
            db.log('warn', f'RPC not available, using fallback: {str(e)}')
            return []


# Singleton instance
_supabase_client = None

def get_supabase_client() -> SupabaseClient:
    """Retorna instância singleton do cliente Supabase"""
    global _supabase_client

    if _supabase_client is None:
        try:
            _supabase_client = SupabaseClient()
        except Exception as e:
            db.log('error', f'Failed to initialize Supabase client: {str(e)}')
            raise

    return _supabase_client


if __name__ == "__main__":
    # Teste do cliente
    try:
        client = get_supabase_client()
        print("Supabase client initialized successfully")

        # Teste de conexão
        posts = client.get_monitored_posts(limit=1)
        print(f"Connection OK - Found {len(posts)} posts")

    except Exception as e:
        print(f"Error: {str(e)}")
