#!/usr/bin/env python3
import sys, os
from playwright.sync_api import sync_playwright

def interactive_login(tp):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        if tp == 'instagram':
            page.goto('https://www.instagram.com/accounts/login/')
            print('Please login to Instagram in the opened browser. Once logged in, press Enter here.')
            input()
            path = os.path.join('storage','ig_storage.json')
            context.storage_state(path=path)
            print('Saved IG storage to', path)
        elif tp == 'whatsapp':
            page.goto('https://web.whatsapp.com/')
            print('Please scan QR code / login to WhatsApp Web in the opened browser. Once ready, press Enter here.')
            input()
            path = os.path.join('storage','wa_storage.json')
            context.storage_state(path=path)
            print('Saved WA storage to', path)
        browser.close()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python scripts/interactive_login.py [instagram|whatsapp]")
    else:
        interactive_login(sys.argv[1])
