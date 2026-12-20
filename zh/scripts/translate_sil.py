#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sil-Q 数据汉化脚本
- 源：/sdcard/Download/DSH-Go/sil-orig/lib/edit (UTF-8)
- 输出：/sdcard/Download/DSH-Go/sil-zh/lib/edit (GBK)
- 复用 Tome2 的离线模型与翻译缓存逻辑
"""
import os, re, json, sys, importlib.util

BASE = '/root/test/tome2-zh'
spec = importlib.util.spec_from_file_location('h1', BASE + '/translate_help.py')
h1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(h1)

sys.path.insert(0, BASE)
from sil_terms import NAME_FULL, SEG_OVERRIDES

SIL_SRC = '/sdcard/Download/DSH-Go/sil-orig/lib'
SIL_OUT = '/sdcard/Download/DSH-Go/sil-zh/lib'
SIL_CACHE = BASE + '/sil_cache.json'
LOG = BASE + '/sil_translate.log'

def log(m):
    print(m, flush=True)
    with open(LOG, 'a') as f:
        f.write(m + '\n')

# ---------- 名称 ----------
# 含 & 和 ~ 的物品名：保留标记，只翻译文本
NAME_MARK = re.compile(r'([&~])')

def tr_name(text, T):
    text = text.strip()
    if not text or not re.search(r'[A-Za-z]', text):
        return text
    parts = NAME_MARK.split(text)
    out = []
    for p in parts:
        if p in ('&', '~'):
            out.append(p)
        elif re.search(r'[A-Za-z]', p):
            out.append(T(p.strip()))
        else:
            out.append(p)
    return ''.join(out)

# ---------- 描述文本 ----------
def para_wrap(zh, maxw=74):
    # 用显示宽度折行
    zh = ' '.join(zh.split())
    if not zh:
        return ['']
    lines = []
    cur = ''
    curw = 0
    for ch in zh:
        w = 1 if ord(ch) < 128 else 2
        if curw + w > maxw and cur:
            # 尝试在空格处断行
            sp = cur.rfind(' ')
            if sp > maxw // 2:
                lines.append(cur[:sp].rstrip())
                cur = cur[sp+1:] + ch
                curw = sum(1 if ord(c) < 128 else 2 for c in cur)
                continue
            lines.append(cur.rstrip())
            cur = ch
            curw = w
        else:
            cur += ch
            curw += w
    if cur.strip():
        lines.append(cur.rstrip())
    return lines or ['']

def is_art_line(s):
    """判断地图/ASCII 行：字符集很杂、几乎无英文单词"""
    t = s.strip()
    if not t:
        return False
    if re.search(r'[A-Za-z]{3,}', t):
        return False
    # 地图行以大段符号构成
    if len(t) > 10 and sum(1 for c in t if c in '#%&*+^~<>.@=[]{}|\\/`)') >= len(t) * 0.25:
        return True
    return False

# 家族别名/短名（house.txt 的 A:/B: 字段，仅用于显示）
HOUSE_AB = {
    'Houseless': '无家族',
    "Feanor's House": '费诺家族', 'Feanor': '费诺',
    "Fingolfin's House": '芬国昐家族', 'Fingolfin': '芬国昐',
    "Finarfin's House": '费纳芬家族', 'Finarfin': '费纳芬',
    'Doriath': '多瑞亚斯', 'Nogrod': '诺格罗德', 'Belegost': '贝烈戈斯特',
    "Beor's House": '贝奥家族', 'Beor': '贝奥',
    "Haleth's House": '哈拉丁家族', 'Haleth': '哈拉丁',
    "Hador's House": '哈多家族', 'Hador': '哈多',
    'the Falas': '法拉斯', 'Falathrim': '法拉瑟瑞姆',
}

# 文件类型配置
# 文件 -> 是否翻译 N 名称、是否翻译 D 描述
FILE_CFG = {
    'ability.txt':  (True, True),
    'artefact.txt': (True, True),
    'flavor.txt':   (True, True),
    'history.txt':  (False, True),   # N 是数值索引
    'house.txt':    (True, True),
    'monster.txt':  (True, True),
    'object.txt':   (True, True),
    'race.txt':     (True, True),
    'special.txt':  (True, False),
    'terrain.txt':  (True, False),
    'vault.txt':    (True, False),   # D 是地图
    'limits.txt':   (False, False),
    'names.txt':    (False, False),  # 随机名生成器，不翻译
}

# 名称带前缀层级的文件（N:index:name）
def parse_n(line, fn):
    """返回 (prefix, name) 或 None"""
    if not line.startswith('N:'):
        return None
    body = line[2:]
    if fn == 'history.txt' or fn == 'flavor.txt':
        return None
    # N:<digits>:<name>
    m = re.match(r'^(\d+:)(.*)$', body)
    if m:
        return m.group(1), m.group(2)
    return None

def is_translatable_name(name):
    t = name.strip()
    if not t:
        return False
    if t in ('<player>', '<pile>', '<darkness>'):
        return False
    if t.startswith('unused'):
        return False
    if not re.search(r'[A-Za-z]', t):
        return False
    return True

def tr_name_cached(name, cache):
    """翻译名称，保留 & 和 ~ 标记及其相对位置"""
    name = ' '.join(name.split())
    if name.strip() in NAME_FULL:
        return NAME_FULL[name.strip()]
    # 记录标记位置
    tokens = re.split(r'([&~])', name)
    out = []
    for p in tokens:
        if p in ('&', '~'):
            out.append(p)
            continue
        q = p.strip()
        if not q:
            continue
        if re.search(r'[A-Za-z]', q):
            out.append(cache.get(q, q))
        else:
            out.append(q)
    # 重新拼接：& 后面保留一个空格，~ 紧贴前面的文字，其余用空格
    res = ''
    for i, tok in enumerate(out):
        if tok == '&':
            res += '& ' if res == '' else ' & '
        elif tok == '~':
            res += '~'
        else:
            if res and res[-1] not in (' ', '~'):
                res += ' '
            if res.endswith('&'):
                res += ' '
            res += tok
    return res.strip()


def main():
    cache = {}
    if os.path.exists(SIL_CACHE):
        cache = json.load(open(SIL_CACHE))
    # 人工术语表覆盖机翻结果（每次运行强制生效）
    cache.update(SEG_OVERRIDES)
    T = h1.Translator(cache)
    log(f'sil cache loaded: {len(cache)}')
    json.dump(cache, open(SIL_CACHE, 'w'), ensure_ascii=False)

    files = sorted(f for f in os.listdir(os.path.join(SIL_SRC, 'edit')) if f.endswith('.txt'))
    pending = []      # strings needing translation
    pending_set = set()

    def need(s):
        if s not in cache and s not in pending_set and re.search(r'[A-Za-z]', s):
            pending.append(s); pending_set.add(s)

    # ---- Pass 1: collect ----
    parsed = {}  # fn -> list of (kind, ...)
    for fn in files:
        tn, td = FILE_CFG.get(fn, (False, False))
        text = open(os.path.join(SIL_SRC, 'edit', fn), encoding='utf-8', errors='ignore').read()
        lines = text.split('\n')
        out = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if tn and line.startswith('N:'):
                n = parse_n(line, fn)
                if n and is_translatable_name(n[1]):
                    raw_name = n[1].strip()
                    core = raw_name.strip().strip('&').strip().strip('~').strip()
                    if core and re.search(r'[A-Za-z]', core):
                        need(core)
                    out.append(('N', n[0], raw_name)); i += 1; continue
                out.append(('raw', line)); i += 1; continue
            if td and line.startswith('D:'):
                # 连续 D: 段落合并
                j = i; parts = []
                while j < len(lines) and lines[j].startswith('D:'):
                    parts.append(lines[j][2:]); j += 1
                para = ' '.join(p.strip() for p in parts if p.strip()).strip()
                if para and re.search(r'[A-Za-z]', para) and not is_art_line(para):
                    need(para)
                    out.append(('D', para, j - i)); i = j; continue
                out.extend(('raw', l) for l in lines[i:j]); i = j; continue
            out.append(('raw', line)); i += 1
        parsed[fn] = out

    log(f'unique new strings: {len(pending)}')

    # ---- Pass 2: translate ----
    ROUND = 150
    for st in range(0, len(pending), ROUND):
        batch = pending[st:st + ROUND]
        res = T.translate_many(batch)
        for src, zh in zip(batch, res):
            if zh and zh != src:
                zh = h1.clean_out(zh)
                cache[src] = zh
        json.dump(cache, open(SIL_CACHE, 'w'), ensure_ascii=False)
        log(f'translated {st + len(batch)}/{len(pending)}')

    # ---- Pass 3: write GBK ----
    os.makedirs(os.path.join(SIL_OUT, 'edit'), exist_ok=True)
    for fn in files:
        tn, td = FILE_CFG.get(fn, (False, False))
        out_lines = []
        for item in parsed[fn]:
            if item[0] == 'raw':
                out_lines.append(item[1]); continue
            if item[0] == 'N':
                _, prefix, name = item
                # 保留名称中的 & 与 ~ 标记：只翻译中间的文本
                # 保留名称中的 & 与 ~ 标记：只翻译标记之间的文本
                zh = tr_name_cached(name, cache)
                out_lines.append('N:' + prefix + zh)
                continue
            if item[0] == 'D':
                _, para, nlines = item
                zh = cache.get(para, para)
                zh = h1.clean_out(zh)
                wrapped = para_wrap(zh, 74)
                for w in wrapped:
                    out_lines.append('D:' + w)
        if fn == 'house.txt':
            fixed = []
            for l in out_lines:
                if l.startswith('A:') or l.startswith('B:'):
                    name = l[2:].strip()
                    if name in HOUSE_AB:
                        l = l[:2] + HOUSE_AB[name]
                fixed.append(l)
            out_lines = fixed
        txt = '\n'.join(out_lines)
        open(os.path.join(SIL_OUT, 'edit', fn), 'w', encoding='utf-8').write(txt)
        # GBK encode
        data = txt.encode('gbk', errors='replace')
        open(os.path.join(SIL_OUT, 'edit', fn), 'wb').write(data)

    # copy untouched lib subdirs (pref, docs, etc) into output for convenience? Only edit needed for now.
    log('sil data written to ' + SIL_OUT)

if __name__ == '__main__':
    main()
