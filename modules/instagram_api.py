import os
import json
from modules import db

try:
    from instagrapi import Client
    from instagrapi.exceptions import LoginRequired, ChallengeRequired, PleaseWaitFewMinutes
except Exception as e:
    db.log('warn', f'Instagrapi import failed: {str(e)}')
    Client = None

SESSION_FILE = 'storage/ig_session.json'

def get_client():
    """Get Instagram client instance"""
    if Client is None:
        return None
    
    cl = Client()
    cl.delay_range = [1, 3]  # Delay between requests to avoid rate limiting
    
    # Optional: Configure proxy if available in config
    cfg = db.read_config()
    proxy = cfg.get('INSTAGRAM_PROXY', None)
    if proxy:
        cl.set_proxy(proxy)
        db.log('info', f'Using proxy: {proxy}')
    
    return cl

def load_session(cl):
    """Load saved session if exists"""
    if os.path.exists(SESSION_FILE):
        try:
            cl.load_settings(SESSION_FILE)
            db.log('info', 'Instagram session loaded from file')
            return True
        except Exception as e:
            db.log('warn', f'Failed to load session: {str(e)}')
            return False
    return False

def save_session(cl):
    """Save session to file"""
    try:
        cl.dump_settings(SESSION_FILE)
        db.log('info', 'Instagram session saved to file')
        return True
    except Exception as e:
        db.log('error', f'Failed to save session: {str(e)}')
        return False

def login(username, password):
    """Login to Instagram and save session"""
    if Client is None:
        return False, 'instagrapi not installed'
    
    try:
        cl = get_client()
        
        # Try to load existing session first
        if load_session(cl):
            try:
                # Verify session is still valid
                cl.get_timeline_feed()
                db.log('info', f'Existing session valid for {username}')
                return True, 'session-reused'
            except LoginRequired:
                db.log('info', 'Session expired, logging in again')
        
        # Perform fresh login
        db.log('info', f'Attempting Instagram login for {username}')
        cl.login(username, password)
        
        # Save session for future use
        save_session(cl)
        
        db.log('info', f'Instagram login successful for {username}')
        return True, 'login-success'
        
    except ChallengeRequired as e:
        db.log('error', f'Instagram challenge required: {str(e)}')
        return False, 'challenge-required'
    except PleaseWaitFewMinutes as e:
        db.log('error', f'Instagram rate limit: {str(e)}')
        return False, 'rate-limit'
    except Exception as e:
        db.log('error', f'Instagram login error: {str(e)}')
        return False, str(e)

def check_session():
    """Check if valid Instagram session exists"""
    if Client is None:
        return False
    
    if not os.path.exists(SESSION_FILE):
        return False
    
    try:
        cl = get_client()
        if load_session(cl):
            # Try a simple API call to verify session
            cl.get_timeline_feed()
            return True
    except Exception as e:
        db.log('warn', f'Session check failed: {str(e)}')
        return False
    
    return False

def post(item):
    """Post image to Instagram"""
    cfg = db.read_config()
    auto = cfg.get('AUTOMATIC_POSTING', False)
    
    if not auto or Client is None:
        db.append_outbox(item)
        db.update_metrics({'event': 'ig_saved', 'status': 'simulate'})
        return False, 'simulate'
    
    try:
        cl = get_client()
        
        # Load session
        if not load_session(cl):
            db.log('error', 'No Instagram session found. Please login first.')
            db.append_outbox(item)
            return False, 'no-session'
        
        # Verify session is valid
        try:
            cl.get_timeline_feed()
        except LoginRequired:
            db.log('error', 'Instagram session expired. Please login again.')
            db.append_outbox(item)
            return False, 'session-expired'
        
        # Get image path and caption
        img_path = item.get('image')
        caption = item.get('caption', '')
        
        if not img_path or not os.path.exists(img_path):
            db.log('error', f'Image not found: {img_path}')
            return False, 'image-not-found'
        
        # Convert SVG to PNG if needed
        if img_path.endswith('.svg'):
            # For SVG, we need to convert to PNG first
            # Using Pillow or reportlab (already in dependencies)
            from PIL import Image
            import cairosvg
            
            png_path = img_path.replace('.svg', '.png')
            try:
                cairosvg.svg2png(url=img_path, write_to=png_path)
                img_path = png_path
            except:
                # If cairosvg not available, skip SVG conversion
                db.log('warn', 'SVG conversion failed, trying direct upload')
        
        # Upload photo
        db.log('info', f'Uploading photo to Instagram: {img_path}')
        media = cl.photo_upload(img_path, caption)
        
        db.log('info', f'Instagram post successful! Media ID: {media.pk}')
        db.update_metrics({'event': 'ig_post', 'status': 'ok'})
        
        return True, 'posted'
        
    except LoginRequired:
        db.log('error', 'Instagram session expired during posting')
        db.append_outbox(item)
        return False, 'session-expired'
    except Exception as e:
        db.log('error', f'Instagram post error: {str(e)}')
        db.append_outbox(item)
        db.update_metrics({'event': 'ig_post', 'status': 'error'})
        return False, str(e)
