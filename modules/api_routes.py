#!/usr/bin/env python3
"""
API Routes Modernizadas - Suporte a Supabase + JSON Legacy
Sistema híbrido que mantém compatibilidade com JSON enquanto migra para Supabase
"""
from flask import Blueprint, jsonify, request
from modules import db
from datetime import datetime, timedelta
import os

# Tentar usar Supabase, fallback para JSON
USE_SUPABASE = os.getenv('VITE_SUPABASE_URL') and os.getenv('VITE_SUPABASE_ANON_KEY')

if USE_SUPABASE:
    try:
        from modules.supabase_client import get_supabase_client
        supabase = get_supabase_client()
        db.log('info', 'Using Supabase for data storage')
    except Exception as e:
        db.log('warn', f'Supabase not available, using JSON fallback: {str(e)}')
        USE_SUPABASE = False
        supabase = None
else:
    db.log('info', 'Using JSON for data storage (legacy mode)')
    supabase = None

# Blueprint para analytics
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

# ==========================================
# ANALYTICS ENDPOINTS
# ==========================================

@analytics_bp.route('/overview')
def analytics_overview():
    """Dashboard overview com estatísticas agregadas"""
    try:
        if USE_SUPABASE and supabase:
            # Buscar dados do Supabase
            instagram_posts = supabase.get_monitored_posts('instagram', limit=1000)
            linkedin_posts = supabase.get_monitored_posts('linkedin', limit=1000)

            instagram_comments = supabase.get_comments_today('instagram')
            linkedin_comments = supabase.get_comments_today('linkedin')

            # Calcular estatísticas
            today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

            posts_today = len([p for p in instagram_posts + linkedin_posts
                              if datetime.fromisoformat(p['found_at']) >= today])

            comments_today = len(instagram_comments) + len(linkedin_comments)

            pending_posts = len([p for p in instagram_posts + linkedin_posts
                                if not p['commented']])

            # Estatísticas por plataforma
            platform_stats = {
                'instagram': len(instagram_posts),
                'linkedin': len(linkedin_posts)
            }

            # Atividade semanal
            weekly_activity = calculate_weekly_activity(instagram_posts + linkedin_posts,
                                                       instagram_comments + linkedin_comments)

        else:
            # Fallback JSON
            all_posts = db.get_monitored_posts()
            posts_today = len([p for p in all_posts
                              if datetime.fromisoformat(p.get('found_at', '')).date() == datetime.now().date()])

            comments_today = len(db.get_comments_today())
            pending_posts = len(db.get_pending_posts())

            platform_stats = {
                'instagram': len([p for p in all_posts if p.get('platform') == 'instagram']),
                'linkedin': 0
            }

            weekly_activity = {
                'labels': ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sab', 'Dom'],
                'posts': [0, 0, 0, 0, 0, 0, 0],
                'comments': [0, 0, 0, 0, 0, 0, 0]
            }

        return jsonify({
            'postsToday': posts_today,
            'commentsToday': comments_today,
            'pendingPosts': pending_posts,
            'platformStats': platform_stats,
            'weeklyActivity': weekly_activity,
            'conversionRate': calculate_conversion_rate(posts_today, comments_today)
        })

    except Exception as e:
        db.log('error', f'Analytics overview error: {str(e)}')
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/daily-stats')
def daily_stats():
    """Estatísticas diárias dos últimos 30 dias"""
    try:
        days = int(request.args.get('days', 30))

        if USE_SUPABASE and supabase:
            # Buscar posts e comentários
            posts = supabase.get_monitored_posts(limit=5000)

            # Agrupar por dia
            stats_by_day = {}

            for post in posts:
                date = datetime.fromisoformat(post['found_at']).date()
                date_str = date.isoformat()

                if date_str not in stats_by_day:
                    stats_by_day[date_str] = {
                        'date': date_str,
                        'posts': 0,
                        'comments': 0,
                        'platforms': {'instagram': 0, 'linkedin': 0}
                    }

                stats_by_day[date_str]['posts'] += 1
                stats_by_day[date_str]['platforms'][post['platform']] += 1

                if post['commented']:
                    stats_by_day[date_str]['comments'] += 1

            # Converter para lista e ordenar
            stats_list = list(stats_by_day.values())
            stats_list.sort(key=lambda x: x['date'], reverse=True)

            return jsonify({
                'stats': stats_list[:days]
            })
        else:
            # Fallback JSON
            return jsonify({'stats': []})

    except Exception as e:
        db.log('error', f'Daily stats error: {str(e)}')
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/top-keywords')
def top_keywords():
    """Top palavras-chave encontradas"""
    try:
        platform = request.args.get('platform')

        if USE_SUPABASE and supabase:
            posts = supabase.get_monitored_posts(platform=platform, limit=1000)

            # Contar keywords
            keyword_counts = {}
            for post in posts:
                for keyword in post.get('keywords_found', []):
                    keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1

            # Ordenar e pegar top 10
            top_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]

            return jsonify({
                'keywords': [{'keyword': k, 'count': c} for k, c in top_keywords]
            })
        else:
            # Fallback JSON
            return jsonify({'keywords': []})

    except Exception as e:
        db.log('error', f'Top keywords error: {str(e)}')
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/performance')
def performance_metrics():
    """Métricas de performance do sistema"""
    try:
        if USE_SUPABASE and supabase:
            # Buscar dados dos últimos 7 dias
            start_date = datetime.now() - timedelta(days=7)

            posts = supabase.get_monitored_posts(limit=5000)
            recent_posts = [p for p in posts
                           if datetime.fromisoformat(p['found_at']) >= start_date]

            comments = supabase.get_comment_history(limit=1000)
            recent_comments = [c for c in comments
                              if datetime.fromisoformat(c['created_at']) >= start_date]

            # Calcular métricas
            total_posts = len(recent_posts)
            total_comments = len(recent_comments)
            success_comments = len([c for c in recent_comments if c['status'] == 'success'])

            # Tempo médio para comentar
            avg_time_to_comment = 0
            if total_comments > 0:
                times = []
                for comment in recent_comments:
                    # Encontrar post relacionado
                    post = next((p for p in recent_posts
                               if p['url'] == comment.get('post_url')), None)
                    if post and post.get('commented_at'):
                        found_time = datetime.fromisoformat(post['found_at'])
                        commented_time = datetime.fromisoformat(post['commented_at'])
                        times.append((commented_time - found_time).total_seconds() / 3600)

                if times:
                    avg_time_to_comment = sum(times) / len(times)

            return jsonify({
                'totalPosts': total_posts,
                'totalComments': total_comments,
                'successRate': (success_comments / total_comments * 100) if total_comments > 0 else 0,
                'avgTimeToComment': round(avg_time_to_comment, 2),
                'postsPerDay': round(total_posts / 7, 1),
                'commentsPerDay': round(total_comments / 7, 1)
            })
        else:
            # Fallback JSON
            return jsonify({
                'totalPosts': 0,
                'totalComments': 0,
                'successRate': 0,
                'avgTimeToComment': 0,
                'postsPerDay': 0,
                'commentsPerDay': 0
            })

    except Exception as e:
        db.log('error', f'Performance metrics error: {str(e)}')
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/export/<format>')
def export_data(format):
    """Exporta dados em CSV ou JSON"""
    try:
        if format not in ['csv', 'json']:
            return jsonify({'error': 'Invalid format'}), 400

        platform = request.args.get('platform')
        data_type = request.args.get('type', 'posts')  # posts ou comments

        if USE_SUPABASE and supabase:
            if data_type == 'posts':
                data = supabase.get_monitored_posts(platform=platform, limit=5000)
            else:
                data = supabase.get_comment_history(platform=platform, limit=5000)
        else:
            if data_type == 'posts':
                data = db.get_monitored_posts()
            else:
                data = db.get_comment_history()

        if format == 'json':
            return jsonify({'data': data})
        else:
            # CSV export
            import csv
            from io import StringIO

            output = StringIO()

            if data and len(data) > 0:
                writer = csv.DictWriter(output, fieldnames=data[0].keys())
                writer.writeheader()
                writer.writerows(data)

            response = app.make_response(output.getvalue())
            response.headers['Content-Type'] = 'text/csv'
            response.headers['Content-Disposition'] = f'attachment; filename={data_type}_{datetime.now().strftime("%Y%m%d")}.csv'

            return response

    except Exception as e:
        db.log('error', f'Export error: {str(e)}')
        return jsonify({'error': str(e)}), 500


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def calculate_weekly_activity(posts, comments):
    """Calcula atividade dos últimos 7 dias"""
    today = datetime.now().date()

    weekly_data = {
        'labels': [],
        'posts': [0] * 7,
        'comments': [0] * 7
    }

    # Gerar labels dos últimos 7 dias
    days_pt = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sab']

    for i in range(6, -1, -1):
        date = today - timedelta(days=i)
        day_name = days_pt[date.weekday()]
        weekly_data['labels'].append(day_name)

        # Contar posts desse dia
        day_posts = [p for p in posts
                    if datetime.fromisoformat(p['found_at']).date() == date]
        weekly_data['posts'][6-i] = len(day_posts)

        # Contar comentários desse dia
        day_comments = [c for c in comments
                       if datetime.fromisoformat(c['created_at']).date() == date]
        weekly_data['comments'][6-i] = len(day_comments)

    return weekly_data


def calculate_conversion_rate(posts, comments):
    """Calcula taxa de conversão (posts -> comentários)"""
    if posts == 0:
        return 0
    return round((comments / posts) * 100, 1)


# Exportar blueprint
def register_analytics_routes(app):
    """Registra rotas de analytics no app Flask"""
    app.register_blueprint(analytics_bp)
    db.log('info', 'Analytics routes registered')
