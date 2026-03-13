#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Script to fix template syntax error in competicoes.html"""

import os

template_path = 'templates/competicoes.html'

# Read the file
with open(template_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the syntax error
content = content.replace("comp.status=='active'", "comp.status == 'active'")

# Write back
with open(template_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Template fixed successfully!")
