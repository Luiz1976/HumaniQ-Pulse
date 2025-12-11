try:
    from instagrapi import Client
    print("instagrapi imported successfully")
except Exception as e:
    print(f"instagrapi failed to import: {e}")
