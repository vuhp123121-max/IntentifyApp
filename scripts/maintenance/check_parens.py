#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Check parenthesis balance in generate_report.py"""
from pathlib import Path

project_root = Path(__file__).resolve().parents[2]
with (project_root / "scripts" / "reports" / "generate_report.py").open("r", encoding="utf-8") as f:
    content = f.read()

open_paren = 0
open_brack = 0
open_brace = 0
in_string = False
string_char = None

i = 0
while i < len(content):
    c = content[i]

    # Handle strings
    if c in ('"', "'") and (i == 0 or content[i-1] != '\\'):
        if in_string:
            if c == string_char:
                in_string = False
        else:
            in_string = True
            string_char = c
    elif in_string:
        if c == '\\':
            i += 1  # skip escaped char
            continue

    # Handle delimiters
    if not in_string:
        if c == '(':
            open_paren += 1
        elif c == ')':
            open_paren -= 1
            if open_paren < 0:
                print(f'Extra ) at position {i}')
                open_paren = 0
        elif c == '[':
            open_brack += 1
        elif c == ']':
            open_brack -= 1
            if open_brack < 0:
                print(f'Extra ] at position {i}')
                open_brack = 0
        elif c == '{':
            open_brace += 1
        elif c == '}':
            open_brace -= 1
            if open_brace < 0:
                print(f'Extra }} at position {i}')
                open_brace = 0

    i += 1

print(f'Final: paren={open_paren}, bracket={open_brack}, brace={open_brace}')
