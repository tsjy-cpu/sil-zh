#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 ui_translate_msg 接入消息与 text_out 输出路径。"""
W = '/sdcard/Download/DSH-Go/sil-src-tmp/'

def patch_util():
    p = W + 'util.c'
    s = open(p).read()
    old = '''static void msg_print_aux(u16b type, cptr msg)
{
    int n;
    char* t;
    char buf[1024];
    byte color;
    int w, h;

    /* Obtain the size */
    (void)Term_get_size(&w, &h);'''
    new = '''static void msg_print_aux(u16b type, cptr msg)
{
    int n;
    char* t;
    char buf[1024];
    byte color;
    int w, h;

    /* Chinese UI translation (exact-match table) */
    if (msg)
        msg = ui_translate_msg(msg);

    /* Obtain the size */
    (void)Term_get_size(&w, &h);'''
    assert old in s, 'msg_print_aux pattern not found'
    s = s.replace(old, new, 1)

    old2 = '''void msg_format(cptr fmt, ...)
{
    va_list vp;

    char buf[1024];

    /* Begin the Varargs Stuff */
    va_start(vp, fmt);'''
    new2 = '''void msg_format(cptr fmt, ...)
{
    va_list vp;

    char buf[1024];

    /* Translate the format string before formatting (placeholders preserved). */
    fmt = ui_translate_msg(fmt);

    /* Begin the Varargs Stuff */
    va_start(vp, fmt);'''
    assert old2 in s, 'msg_format pattern not found'
    s = s.replace(old2, new2, 1)

    open(p, 'w').write(s)
    print('patched util.c')

def patch_externs():
    p = W + 'externs.h'
    s = open(p).read()
    old = 'extern void text_out_c(byte a, cptr str);\n'
    assert old in s
    s = s.replace(old, old + 'extern const char* ui_translate_msg(const char* s);\nextern const char* ui_translate_ui(const char* s);\n', 1)
    open(p, 'w').write(s)
    print('patched externs.h')

def patch_cmake():
    p = W + 'CMakeLists.txt'
    s = open(p).read()
    old = '    src/use-obj.c\n    src/util.c\n'
    assert old in s
    s = s.replace(old, '    src/use-obj.c\n    src/ui_zh.c\n    src/util.c\n', 1)
    open(p, 'w').write(s)
    print('patched CMakeLists.txt')

if __name__ == '__main__':
    patch_util()
    patch_externs()
    patch_cmake()
