"""Analyze the dist/index.html to understand what build_frontend.py injects."""
import re

with open('frontend/dist/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

lines = content.split('\n')
print(f'Total lines: {len(lines)}')
print(f'Total chars: {len(content):,}')

# Find key injected sections
markers = [
    ('Supabase CDN tag', 'cdn.jsdelivr.net/npm/@supabase'),
    ('Auth Modal block', 'SUPABASE AUTHENTICATION MODAL'),
    ('Adapter block', 'SUPABASE AUTHENTICATION & STRICT'),
    ('Google script.run mock', 'isGasEnvironment'),
    ('handleProfilePillClick', 'handleProfilePillClick'),
    ('openAuthModal', 'function openAuthModal'),
]

for label, pattern in markers:
    idx = content.find(pattern)
    if idx >= 0:
        line = content[:idx].count('\n') + 1
        print(f'{label}: line {line}')
    else:
        print(f'{label}: NOT FOUND')
