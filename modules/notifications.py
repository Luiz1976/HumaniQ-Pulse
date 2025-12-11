#!/usr/bin/env python3
"""
Sistema de Notificações para Listener
Envia alertas quando comentários são feitos no Instagram
"""
from modules import db
from datetime import datetime

def send_comment_notification(comment_data):
    """
    Envia notificação quando um comentário é feito
    
    Args:
        comment_data: dict com dados do comentário
            - post_url: URL do post
            - comment_text: texto do comentário
            - username: username do post original
            - keywords_found: palavras-chave encontradas
    """
    try:
        cfg = db.read_config()
        notification_enabled = cfg.get('LISTENER_NOTIFICATIONS', True)
        
        if not notification_enabled:
            return
        
        # Preparar mensagem
        message = format_notification_message(comment_data)
        
        # Salvar notificação no log
        db.log('info', f'[NOTIFICAÇÃO] {message}')
        
        # Salvar em arquivo específico de notificações
        save_notification(comment_data, message)
        
        # TODO: Integrar com WhatsApp/Email/Telegram se configurado
        # Por enquanto, apenas registra no sistema
        
        return True
        
    except Exception as e:
        db.log('error', f'Error sending notification: {str(e)}')
        return False

def format_notification_message(comment_data):
    """Formata mensagem de notificação"""
    post_url = comment_data.get('post_url', '')
    username = comment_data.get('username', 'desconhecido')
    keywords = ', '.join(comment_data.get('keywords_found', []))
    comment_text = comment_data.get('comment_text', '')[:100]
    
    message = f"""
🎯 NOVO COMENTÁRIO POSTADO!

👤 Post de: @{username}
🔑 Keywords: {keywords}
🔗 Link: {post_url}

💬 Comentário:
"{comment_text}..."

✅ Comentário publicado com sucesso!
    """.strip()
    
    return message

def save_notification(comment_data, message):
    """Salva notificação em arquivo específico"""
    import os
    import json
    
    notifications_file = os.path.join(
        os.path.dirname(__file__), 
        '..', 
        'storage', 
        'notifications.json'
    )
    
    # Carregar notificações existentes
    notifications = []
    if os.path.exists(notifications_file):
        try:
            with open(notifications_file, 'r', encoding='utf-8') as f:
                notifications = json.load(f)
        except:
            notifications = []
    
    # Adicionar nova notificação
    notification = {
        'timestamp': datetime.now().isoformat(),
        'type': 'comment_posted',
        'post_url': comment_data.get('post_url'),
        'username': comment_data.get('username'),
        'keywords': comment_data.get('keywords_found', []),
        'comment_text': comment_data.get('comment_text'),
        'message': message
    }
    
    notifications.insert(0, notification)
    notifications = notifications[:100]  # Manter apenas últimas 100
    
    # Salvar
    with open(notifications_file, 'w', encoding='utf-8') as f:
        json.dump(notifications, f, indent=2, ensure_ascii=False)

def get_notifications(limit=20):
    """Retorna notificações recentes"""
    import os
    import json
    
    notifications_file = os.path.join(
        os.path.dirname(__file__), 
        '..', 
        'storage', 
        'notifications.json'
    )
    
    if not os.path.exists(notifications_file):
        return []
    
    try:
        with open(notifications_file, 'r', encoding='utf-8') as f:
            notifications = json.load(f)
        return notifications[:limit]
    except:
        return []

def send_daily_summary():
    """
    Envia resumo diário de atividades do listener
    Chamado pelo scheduler uma vez por dia
    """
    try:
        # Buscar estatísticas do dia
        comments_today = db.get_comments_today()
        posts_today = get_posts_found_today()
        
        if len(comments_today) == 0:
            db.log('info', 'No comments today, skipping daily summary')
            return
        
        # Preparar mensagem de resumo
        message = f"""
📊 RESUMO DIÁRIO - ESCUTA ATIVA INSTAGRAM

📅 Data: {datetime.now().strftime('%d/%m/%Y')}

📈 Estatísticas:
• Posts encontrados: {len(posts_today)}
• Comentários feitos: {len(comments_today)}

🔝 Top Posts Comentados:
        """.strip()
        
        # Adicionar top 5 comentários
        for i, comment in enumerate(comments_today[:5], 1):
            message += f"\n{i}. {comment.get('post_url', 'N/A')}"
        
        # Salvar resumo
        db.log('info', f'[RESUMO DIÁRIO] {message}')
        
        # TODO: Enviar via WhatsApp/Email se configurado
        
        return True
        
    except Exception as e:
        db.log('error', f'Error sending daily summary: {str(e)}')
        return False

def get_posts_found_today():
    """Retorna posts encontrados hoje"""
    from datetime import datetime
    
    posts = db.get_monitored_posts()
    today = datetime.now().date()
    
    posts_today = []
    for post in posts:
        try:
            post_date = datetime.fromisoformat(post.get('found_at', '')).date()
            if post_date == today:
                posts_today.append(post)
        except:
            continue
    
    return posts_today


if __name__ == "__main__":
    # Teste do sistema de notificações
    test_comment = {
        'post_url': 'https://instagram.com/p/ABC123',
        'username': 'usuario_teste',
        'keywords_found': ['nova NR01', 'riscos psicossociais'],
        'comment_text': 'Entendo perfeitamente sua dúvida sobre riscos psicossociais...'
    }
    
    print("=== Teste de Notificação ===")
    send_comment_notification(test_comment)
    print("\nNotificação enviada! Verifique storage/notifications.json")
    
    print("\n=== Notificações Recentes ===")
    notifications = get_notifications(5)
    for notif in notifications:
        print(f"\n{notif['timestamp']}: {notif['type']}")
        print(f"Post: {notif['post_url']}")
