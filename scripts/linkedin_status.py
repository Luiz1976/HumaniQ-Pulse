#!/usr/bin/env python3
"""
Script para verificar status e posts do LinkedIn Listener
"""
import requests
from datetime import datetime

print("=" * 60)
print("LINKEDIN LISTENER - STATUS")
print("=" * 60)
print()

try:
    # Status geral
    response = requests.get('http://localhost:8000/api/linkedin/status')
    status = response.json()
    
    print("📊 STATUS GERAL:")
    print(f"  Ativado: {'✅ SIM' if status.get('enabled') else '❌ NÃO'}")
    print(f"  Comentários hoje: {status.get('comments_today', 0)}/{status.get('max_comments_per_day', 15)}")
    print(f"  Posts pendentes: {status.get('pending_posts', 0)}")
    print(f"  Total monitorados: {status.get('total_monitored_posts', 0)}")
    print()
    
    # Posts encontrados
    posts_response = requests.get('http://localhost:8000/api/linkedin/posts?limit=5')
    posts_data = posts_response.json()
    posts = posts_data.get('posts', [])
    
    if posts:
        print("📝 ÚLTIMOS 5 POSTS ENCONTRADOS:")
        print()
        for i, post in enumerate(posts[:5], 1):
            status_emoji = "✅" if post.get('commented') else "⏳"
            print(f"{i}. {status_emoji} {post.get('author', 'Desconhecido')}")
            print(f"   Keywords: {', '.join(post.get('keywords_found', []))}")
            print(f"   URL: {post.get('url', 'N/A')}")
            print(f"   Encontrado: {post.get('found_at', 'N/A')}")
            print()
    else:
        print("📝 Nenhum post encontrado ainda.")
        print("   Execute: python scripts/linkedin_scan.py")
        print()
    
    # Comentários feitos
    comments_response = requests.get('http://localhost:8000/api/linkedin/comments?limit=3')
    comments_data = comments_response.json()
    comments = comments_data.get('comments', [])
    
    if comments:
        print("💬 ÚLTIMOS 3 COMENTÁRIOS:")
        print()
        for i, comment in enumerate(comments[:3], 1):
            print(f"{i}. {comment.get('comment_text', '')[:100]}...")
            print(f"   Status: {comment.get('status', 'N/A')}")
            print(f"   URL: {comment.get('post_url', 'N/A')}")
            print()
    
    print("=" * 60)
    
except Exception as e:
    print(f"❌ Erro: {str(e)}")
