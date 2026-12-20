#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ToME2 帮助文档汉化（机翻）
- 源：/sdcard/Download/DSH-Go/tome2-orig/help
- 输出：/sdcard/Download/DSH-Go/tome2-zh/lib/help（GBK 编码）
- 复用主翻译缓存 cache.json，额外缓存写入 help_cache.json
- 保留全部帮助标记：#####颜色码、~~~~~锚点、*****链接、|||||颜色、&&&&&图块、
  [[[[[彩色字]]]]]、{{{{{HTML去除}}}}} 等
"""
import os, re, json, sys, time, shutil
import ctranslate2, sentencepiece as spm

HELP_SRC = '/sdcard/Download/DSH-Go/tome2-orig/help'
OUT_DIR = '/sdcard/Download/DSH-Go/tome2-zh/lib/help'
WORK_DIR = '/root/test/tome2-zh/help_work'
CACHE = '/root/test/tome2-zh/cache.json'
HCACHE = '/root/test/tome2-zh/help_cache.json'
LOG = '/root/test/tome2-zh/help_translate.log'
MODEL = '/root/test/tome2-zh/models/en_zh'

WRAP = 76

logs = []
def log(m):
    print(m, flush=True)
    logs.append(m)

# ---------- 通用 ----------
def gbk_ok(ch):
    try:
        ch.encode('gbk'); return True
    except UnicodeEncodeError:
        return False

def clean_out(s):
    """清理机翻输出里的异常字符和标记"""
    s = s.replace('▁', ' ').replace('・', '·').replace('\u200b', '')
    out = []
    for ch in s:
        if ch == '\n':
            continue
        if gbk_ok(ch):
            out.append(ch)
    s = ''.join(out)
    s = re.sub(r'\s+', ' ', s).strip()
    return s

def cw(ch):
    return 1 if ord(ch) < 128 else 2

def wrap_gbk(text, maxw=WRAP):
    text = ' '.join(text.split())
    if not text:
        return ['']
    tokens = []
    buf = ''
    for ch in text:
        if ord(ch) < 128 and not ch.isspace():
            buf += ch
        else:
            if buf: tokens.append(buf); buf = ''
            tokens.append(ch)
    if buf: tokens.append(buf)
    lines = []; cur = ''; curw = 0
    for tok in tokens:
        if tok.isspace():
            if cur: cur += ' '; curw += 1
            continue
        tw = sum(cw(c) for c in tok)
        if tw > maxw:
            for ch in tok:
                if curw + cw(ch) > maxw and cur.strip():
                    lines.append(cur.rstrip()); cur = ''; curw = 0
                cur += ch; curw += cw(ch)
            continue
        if curw + tw > maxw and cur.strip():
            lines.append(cur.rstrip()); cur = tok; curw = tw
        else:
            cur += tok; curw += tw
    if cur.strip(): lines.append(cur.rstrip())
    return lines or ['']

# ---------- 结构标记识别 ----------
CODE_CHARS = set('#%&*+^~<>@=[]{}\\|`')

def is_special_line(line):
    """这些行整体不翻译"""
    s = line.strip()
    if not s:
        return True
    if s.startswith(('#####', '~~~~~', '|||||', '&&&&&')):
        return True
    # 链接行：可能是多个链接或多行链接菜单
    if '*****' in s:
        return True
    # 彩色字/HTML 记号
    if '[[[[[' in s or '{{{{{' in s or '=====' in s:
        return True
    return False

def is_decoration(s):
    """ASCII 图形/表格/分隔线，不翻译"""
    t = s.strip()
    if not t:
        return True
    # 太像图形/表格
    if len(t) < 3:
        return True
    # 分隔线
    if re.fullmatch(r'[-=_~*#.+: ]{3,}', t):
        return True
    # 含大量非字母字符
    letters = sum(1 for c in t if c.isalpha() or c == ' ')
    if letters < len(t) * 0.5:
        return True
    # 表格：3 个以上连续空格分隔的列
    if re.search(r'[A-Za-z0-9)\]] {2,}[A-Za-z0-9(\[]', t):
        return True
    # 含大量控制/编码示例
    if '\\' in t and re.search(r'\\(x|e|n|t|0|N)', t):
        return True
    return False

def is_prose(s):
    if is_special_line(s):
        return False
    if is_decoration(s):
        return False
    # 至少包含一个英文单词
    if not re.search(r'[A-Za-z]{2,}', s):
        return False
    return True

def strip_color(line):
    """返回 (前缀, 文本)"""
    if line.startswith('#####'):
        return line[:6], line[6:]
    return '', line

# ---------- 翻译缓存 ----------
def load_cache():
    c = {}
    for p in (CACHE, HCACHE):
        if os.path.exists(p):
            c.update(json.load(open(p)))
    return c

def save_cache(c):
    json.dump(c, open(HCACHE, 'w'), ensure_ascii=False)

# ---------- 离线翻译 ----------
class Translator:
    def __init__(self, cache):
        self.cache = cache
        self.sp = spm.SentencePieceProcessor(model_file=MODEL + '/sentencepiece.model')
        self.tr = ctranslate2.Translator(MODEL + '/model', device='cpu',
                                         compute_type='int8', intra_threads=2, inter_threads=1)

    def toks(self, x):
        return self.sp.encode(x, out_type=str)

    def split_long(self, text, max_tok=300):
        if len(self.toks(text)) <= max_tok:
            return [text]
        parts = re.split(r'(?<=[.!?;:])\s+', text)
        chunks = []; cur = ''
        for p in parts:
            cand = (cur + ' ' + p).strip()
            if len(self.toks(cand)) > max_tok and cur:
                chunks.append(cur); cur = p
            else:
                cur = cand
        if cur: chunks.append(cur)
        out = []
        for c in chunks:
            if len(self.toks(c)) <= max_tok:
                out.append(c); continue
            words = c.split(' '); ch = ''
            for w in words:
                cand = (ch + ' ' + w).strip()
                if len(self.toks(cand)) > max_tok and ch:
                    out.append(ch); ch = w
                else:
                    ch = cand
            if ch: out.append(ch)
        return out or [text]

    def translate_many(self, texts, batch_size=24):
        """texts -> list[str] (same order). Uses cache for hits."""
        out = [None] * len(texts)
        todo_idx = []
        # long texts may split into chunks
        chunk_jobs = []   # (out_idx, chunk_text)
        for i, t in enumerate(texts):
            if t in self.cache:
                out[i] = self.cache[t]
            else:
                chs = self.split_long(t)
                for c in chs:
                    chunk_jobs.append((i, c))
        if not chunk_jobs:
            return out
        # map out_idx -> chunk result indices
        per_idx = {}
        for k, (i, c) in enumerate(chunk_jobs):
            per_idx.setdefault(i, []).append(k)
        chunk_res = [''] * len(chunk_jobs)
        # sort by length for batching
        order = sorted(range(len(chunk_jobs)), key=lambda k: len(chunk_jobs[k][1]))
        for bi in range(0, len(order), batch_size):
            idxs = order[bi:bi + batch_size]
            texts_b = [chunk_jobs[k][1] for k in idxs]
            tk = [self.toks(x) for x in texts_b]
            mx = max(len(x) for x in tk)
            mdl = min(512, max(96, int(mx * 1.8) + 16))
            try:
                res = self.tr.translate_batch(tk, beam_size=1,
                                              max_batch_size=len(tk),
                                              max_decoding_length=mdl)
                outs = [self.sp.decode(r.hypotheses[0]).strip() for r in res]
            except Exception:
                outs = []
                for x in tk:
                    r = self.tr.translate_batch([x], beam_size=1, max_batch_size=1,
                                                max_decoding_length=mdl)
                    outs.append(self.sp.decode(r[0].hypotheses[0]).strip())
            for k, o in zip(idxs, outs):
                chunk_res[k] = clean_out(o)
        for i, klist in per_idx.items():
            zh = ' '.join(chunk_res[k] for k in klist).strip()
            out[i] = zh if zh else None
        return out

# ---------- 文档处理 ----------
def collect_paragraphs(text):
    """把连续散文行合并成段落。返回结构列表:
       ('raw', line)
       ('para', [lines], indent, prefix_list, text)
    """
    lines = text.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if is_special_line(line) or not is_prose(line):
            blocks.append(('raw', line))
            i += 1
            continue
        # 连续散文行（中间无空行/特殊行/装饰行）
        j = i
        group = []
        while j < len(lines) and is_prose(lines[j]):
            group.append(lines[j]); j += 1
        # 每行的颜色前缀都要保存
        prefixes = [strip_color(x) for x in group]
        # 去掉首行缩进作为段落缩进
        first_prefix, first_text = prefixes[0]
        indent = len(first_text) - len(first_text.lstrip(' '))
        texts = [t.strip() for _, t in prefixes]
        # 单行太短（像标题）？仅在多行组里合并
        para = ' '.join(x for x in texts if x).strip()
        blocks.append(('para', group, first_prefix, indent, para, prefixes))
        i = j
    return blocks

def build_help_cache():
    cache = load_cache()
    T = Translator(cache)
    all_paras = []   # (file, block_idx, para_text)
    file_blocks = {}
    files = sorted(f for f in os.listdir(HELP_SRC) if f.endswith(('.txt', '.hlp')))
    for fn in files:
        text = open(os.path.join(HELP_SRC, fn), encoding='utf-8', errors='ignore').read()
        blocks = collect_paragraphs(text)
        file_blocks[fn] = blocks
        for bi, b in enumerate(blocks):
            if b[0] == 'para':
                all_paras.append((fn, bi, b[4]))

    # unique texts not in cache
    uniq = []
    seen = set()
    for fn, bi, p in all_paras:
        if p not in cache and p not in seen:
            uniq.append(p); seen.add(p)
    log(f'help files: {len(files)}, paragraphs: {len(all_paras)}, unique new: {len(uniq)}')

    # translate in rounds of 200
    ROUND = 200
    for st in range(0, len(uniq), ROUND):
        batch = uniq[st:st + ROUND]
        res = T.translate_many(batch)
        new = 0
        for src, zh in zip(batch, res):
            if zh and zh != src:
                cache[src] = zh; new += 1
        save_cache(cache)
        log(f'translated {st + len(batch)}/{len(uniq)} (new {new})')

    # write GBK help files
    os.makedirs(WORK_DIR, exist_ok=True)
    for fn in files:
        blocks = file_blocks[fn]
        out = []
        for b in blocks:
            if b[0] == 'raw':
                out.append(b[1]); continue
            _, group, first_prefix, indent, para, prefixes = b
            zh = cache.get(para)
            if not zh:
                out.extend(group); continue
            lines = wrap_gbk(zh, WRAP)
            for k, w in enumerate(lines):
                if k == 0:
                    out.append(first_prefix + (' ' * indent) + w)
                else:
                    out.append(first_prefix + (' ' * indent) + w)
        open(os.path.join(WORK_DIR, fn), 'w', encoding='utf-8').write('\n'.join(out))

    # encode GBK to output dir
    os.makedirs(OUT_DIR, exist_ok=True)
    for fn in files:
        src = os.path.join(WORK_DIR, fn)
        txt = open(src, encoding='utf-8').read()
        data = txt.encode('gbk', errors='replace')
        open(os.path.join(OUT_DIR, fn), 'wb').write(data)
    log('help written to ' + OUT_DIR)

if __name__ == '__main__':
    build_help_cache()
