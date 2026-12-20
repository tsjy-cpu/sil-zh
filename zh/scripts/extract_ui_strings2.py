#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 Sil-Q 源码中提取传给显示/消息函数的字符串字面量。"""
import os, re, json

SRC = '/sdcard/Download/DSH-Go/sil-src-all'
OUT = '/root/test/tome2-zh/sil_ui_strings2.json'

FUNCS = [
    'Term_putstr', 'Term_addstr', 'c_put_str', 'put_str', 'prt',
    'msg_print', 'msg_format', 'text_out', 'text_out_c', 'note',
]

def decode_c_string(raw):
    out = bytearray(); i = 0; n = len(raw)
    while i < n:
        c = raw[i]
        if c != '\\':
            out.append(ord(c) & 0xFF); i += 1; continue
        i += 1
        if i >= n: break
        e = raw[i]; i += 1
        if e == 'n': out.append(10)
        elif e == 't': out.append(9)
        elif e == 'r': out.append(13)
        elif e == '\\': out.append(92)
        elif e == '"': out.append(34)
        elif e == "'": out.append(39)
        elif e == '?': out.append(63)
        elif e == 'a': out.append(7)
        elif e == 'b': out.append(8)
        elif e == 'f': out.append(12)
        elif e == 'v': out.append(11)
        elif e == 'x':
            h = ''
            while i < n and raw[i] in '0123456789abcdefABCDEF':
                h += raw[i]; i += 1
            out.append((int(h, 16) if h else 0) & 0xFF)
        elif e in '01234567':
            o = e
            while i < n and raw[i] in '01234567' and len(o) < 3:
                o += raw[i]; i += 1
            out.append(int(o, 8) & 0xFF)
        else:
            out.append(ord(e) & 0xFF)
    return bytes(out)

def extract_literals(text):
    """提取一段 C 代码里的字符串字面量，合并相邻字面量。"""
    text = re.sub(r'^[ \t]*#include[^\n]*', '', text, flags=re.M)
    i = 0; n = len(text); out = []
    while i < n:
        c = text[i]
        if c == '/' and i + 1 < n and text[i+1] == '/':
            j = text.find('\n', i); i = n if j < 0 else j + 1; continue
        if c == '/' and i + 1 < n and text[i+1] == '*':
            j = text.find('*/', i + 2); i = n if j < 0 else j + 2; continue
        if c == "'":
            i += 1
            while i < n:
                if text[i] == '\\': i += 2; continue
                if text[i] == "'": i += 1; break
                i += 1
            continue
        if c == '"':
            buf = b''
            while True:
                i += 1
                raw = []
                while i < n:
                    if text[i] == '\\':
                        raw.append(text[i])
                        if i + 1 < n: raw.append(text[i+1])
                        i += 2; continue
                    if text[i] == '"':
                        i += 1; break
                    raw.append(text[i]); i += 1
                buf += decode_c_string(''.join(raw))
                j = i
                while True:
                    k = j
                    while k < n and text[k] in ' \t\r\n': k += 1
                    if k < n and text[k] == '/' and k + 1 < n and text[k+1] == '/':
                        k = text.find('\n', k); k = n if k < 0 else k; j = k; continue
                    if k < n and text[k] == '/' and k + 1 < n and text[k+1] == '*':
                        k = text.find('*/', k + 2); k = n if k < 0 else k + 2; j = k; continue
                    break
                if k < n and text[k] == '"':
                    i = k; continue
                i = k; break
            out.append(buf)
            continue
        i += 1
    return out

def find_calls(text):
    """返回 (func, args_text) 列表。"""
    results = []
    for fn in FUNCS:
        for m in re.finditer(r'\b' + re.escape(fn) + r'\s*\(', text):
            start = m.end()
            depth = 1; i = start; n = len(text)
            while i < n and depth > 0:
                c = text[i]
                if c == '"':
                    i += 1
                    while i < n:
                        if text[i] == '\\': i += 2; continue
                        if text[i] == '"': i += 1; break
                        i += 1
                    continue
                if c == "'":
                    i += 1
                    while i < n:
                        if text[i] == '\\': i += 2; continue
                        if text[i] == "'": i += 1; break
                        i += 1
                    continue
                if c == '/' and i + 1 < n and text[i+1] == '/':
                    j = text.find('\n', i); i = n if j < 0 else j + 1; continue
                if c == '/' and i + 1 < n and text[i+1] == '*':
                    j = text.find('*/', i + 2); i = n if j < 0 else j + 2; continue
                if c == '(':
                    depth += 1
                elif c == ')':
                    depth -= 1
                    if depth == 0:
                        results.append((fn, text[start:i]))
                        break
                i += 1
    return results

KEY_WORDS = {
    'ESC', 'Esc', 'Enter', 'Space', 'Tab', 'Shift', 'Ctrl', 'Alt',
    'Backspace', 'Delete', 'Home', 'End', 'PgUp', 'PgDn', 'Return',
    'NumLock', 'Numlock', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6', 'F7', 'F8',
    'F9', 'F10', 'F11', 'F12', 'OK', 'Yes', 'No', 'True', 'False',
}
PATH_RE = re.compile(r'^[\w./\\-]+\.(txt|raw|prf|png|jpg|jpeg|pdf|zip|bak|exe|sav|ogg|wav|md|h|c|cmake)$', re.I)
FMT_ONLY_RE = re.compile(r'^(%[-+#0-9.*^\']*(?:hh|h|ll|l|L|z|j|t)?[a-zA-Z%])+$')

def is_candidate(s):
    if len(s) < 2 or len(s) > 1000: return False
    try: s.encode('ascii')
    except UnicodeEncodeError: return False
    if any(ord(c) < 32 and c not in '\n\t\r' for c in s): return False
    if not re.search(r'[A-Za-z]', s): return False
    if s.strip() in KEY_WORDS: return False
    if PATH_RE.match(s.strip()): return False
    if s.startswith('http://') or s.startswith('https://'): return False
    if FMT_ONLY_RE.match(s.strip()): return False
    return True

def main():
    all_strings = {}
    files = sorted(f for f in os.listdir(SRC) if f.endswith('.c'))
    for f in files:
        text = open(os.path.join(SRC, f), 'r', encoding='latin-1').read()
        for fn, args in find_calls(text):
            for b in extract_literals(args):
                try: s = b.decode('ascii')
                except UnicodeDecodeError: continue
                if is_candidate(s):
                    all_strings.setdefault(s, set()).add(f)
    data = {s: sorted(fs) for s, fs in sorted(all_strings.items())}
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, indent=0)
    print('files', len(files), 'unique candidates', len(data))
    from collections import Counter
    c = Counter()
    for s, fs in data.items():
        for f in fs: c[f] += 1
    for f, n in c.most_common(25):
        print(f, n)

if __name__ == '__main__':
    main()
