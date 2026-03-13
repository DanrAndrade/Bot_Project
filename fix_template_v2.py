#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script to fix all template syntax errors in competicoes.html"""

import re

template_path = 'templates/competicoes.html'

# Read the file
with open(template_path, 'r', encoding='utf-8') as f:
    content = f.read()

print("Original file size:", len(content))

# Fix 1: Add spaces around == operator
content = re.sub(r"comp\.status=='active'", "comp.status == 'active'", content)

# Fix 2: Ensure get_status_display is on one line
content = re.sub(
    r'\{\{\s*comp\.get_status_display\s*\}\}',
    '{{ comp.get_status_display }}',
    content,
    flags=re.DOTALL
)

# Fix 3: Ensure equipe.nome is on one line  
content = re.sub(
    r'\{\{\s*equipe\.nome\s*\}\}',
    '{{ equipe.nome }}',
    content,
    flags=re.DOTALL
)

print("Fixed file size:", len(content))

# Write back
with open(template_path, 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(content)

print("Template fixed successfully!")

# Verify the fix
with open(template_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()
    print(f"\nLine 73 after fix: {lines[72].strip()}")
    
# Check for the problematic pattern
if "comp.status=='active'" in content:
    print("WARNING: Old pattern still found!")
else:
    print("SUCCESS: Old pattern removed!")
