import os

file_path = r'c:\Users\Gabriel_Asafe\Desktop\PI FINAL\botscore\templates\competicoes_v2.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the split {{ equipe.nome }}
# We look for "{{" followed by newlines/spaces and "equipe.nome }}"
import re
new_content = re.sub(r'\{\{\s*\n\s*equipe\.nome\s*\}\}', '{{ equipe.nome }}', content)

if content != new_content:
    print("Found split tag. Fixing...")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("File updated.")
else:
    print("Split tag not found using regex. Checking manual string search...")
    # Fallback to direct string replacement if regex fails due to whitespace specifics
    split_string = '{{' + '\n                                        equipe.nome }}'
    print(f"Searching for specific split string...")
    if split_string in content:
         # note: indentation might vary, so regex is safer, but let's try a broader regex
         pass

# Broader regex
new_content_2 = re.sub(r'\{\{\s+equipe\.nome\s+\}\}', '{{ equipe.nome }}', content)
if content != new_content_2:
     print("Found split tag with broader regex. Fixing...")
     with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content_2)
     print("File updated.")
