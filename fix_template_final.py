import os

file_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\botscore\templates\competicoes_v2.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix 1: Add spaces around ==
# We search for the exact problematic string
old_syntax = "comp.status=='active'"
new_syntax = "comp.status == 'active'"

if old_syntax in content:
    print(f"Found syntax error. Fixing...")
    content = content.replace(old_syntax, new_syntax)
else:
    print("Syntax error string not found (maybe already fixed?).")

# Fix 2: Fix whitespace in status display (split across lines)
# The split might vary in whitespace, so we'll use a regex or just target the specific split we saw
import re
# Regex to find 'get_status_display' followed by newlines/spaces and '}}'
content = re.sub(r'\{\{ comp\.get_status_display\s+\}\}', '{{ comp.get_status_display }}', content)

# Write back
with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("File updated.")
