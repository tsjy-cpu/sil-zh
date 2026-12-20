#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给 Sil-Q 增加中英文切换：
- files.c: 保留中文帮助 show_help_screen_zh，加入原版英文帮助 show_help_screen_en，
  根据 sil_use_chinese 选择；加入 ^L 语言切换命令。
- object1.c: 英文模式恢复原版冠词/复数/of 规则。
- variable.c / externs.h / main.c: 全局 sil_use_chinese，由环境变量 SIL_LANG 决定。
- dungeon.c: Ctrl-L 调用 do_cmd_switch_language()。
"""
import re

W = '/sdcard/Download/DSH-Go/sil-src-tmp/'
FILES_C = W + 'files.c'
HELP_ORIG = W + 'help_screen.c.txt'
OBJECT1 = W + 'object1.c'
VARIABLE = W + 'variable.c'
EXTERNS = W + 'externs.h'
MAIN_C = W + 'main.c'
DUNGEON = W + 'dungeon.c'

def c_lit(s):
    b = s.encode('gbk')
    out = ['"']
    for byte in b:
        if byte >= 0x80:
            out.append('\\%03o' % byte)
        elif byte == 0x22:
            out.append('\\"')
        elif byte == 0x5c:
            out.append('\\\\')
        elif byte == 0x0a:
            out.append('\\n')
        elif byte == 0x0d:
            out.append('\\r')
        elif byte == 0x09:
            out.append('\\t')
        else:
            out.append(chr(byte))
    out.append('"')
    return ''.join(out)

def patch_files():
    s = open(FILES_C).read()

    # 1) 当前中文函数改名
    old_sig = 'static void show_help_screen(int i)'
    assert old_sig in s
    s = s.replace(old_sig, 'static void show_help_screen_zh(int i)', 1)

    # 2) 中文帮助页 1 右侧加入 ^l 切换语言
    old_q = '''        c_put_str(TERM_WHITE, " Q", row, 52);
        c_put_str(TERM_SLATE, "\\267\\305\\306\\372\\265\\261\\307\\260\\323\\316\\317\\267", row, 55);
        row++;

        break;
    }'''
    new_q = '''        c_put_str(TERM_WHITE, " Q", row, 52);
        c_put_str(TERM_SLATE, "\\267\\305\\306\\372\\265\\261\\307\\260\\323\\316\\317\\267", row, 55);
        row++;
        c_put_str(TERM_WHITE, "^l", row, 52);
        c_put_str(TERM_SLATE, %s, row, 55);
        row++;

        break;
    }''' % c_lit('切换语言')
    assert old_q in s, 'Chinese Q block not found'
    s = s.replace(old_q, new_q, 1)

    # 3) 插入英文帮助函数
    en = open(HELP_ORIG).read()
    st = en.index('static void show_help_screen(int i)')
    ed = en.index('/*\n * Peruse the On-Line-Help\n */', st)
    en_fn = en[st:ed]
    en_fn = en_fn.replace('static void show_help_screen(int i)',
                          'static void show_help_screen_en(int i)', 1)
    old_en_q = '''        c_put_str(TERM_WHITE, " Q", row, col);
        c_put_str(TERM_SLATE, "abort current game", row, col + 3);
        row++;

        break;
    }'''
    new_en_q = '''        c_put_str(TERM_WHITE, " Q", row, col);
        c_put_str(TERM_SLATE, "abort current game", row, col + 3);
        row++;
        c_put_str(TERM_WHITE, "^l", row, col);
        c_put_str(TERM_SLATE, "switch language", row, col + 3);
        row++;

        break;
    }'''
    assert old_en_q in en_fn, 'English Q block not found'
    en_fn = en_fn.replace(old_en_q, new_en_q, 1)
    zh_sig = 'static void show_help_screen_zh(int i)'
    assert zh_sig in s
    s = s.replace(zh_sig, en_fn + '\n\n' + zh_sig, 1)

    # 4) 调度函数：插在 Peruse 注释前
    marker = '/*\n * Peruse the On-Line-Help\n */'
    assert marker in s
    dispatcher = '''static void show_help_screen(int i)
{
    if (sil_use_chinese)
        show_help_screen_zh(i);
    else
        show_help_screen_en(i);
}

'''
    s = s.replace(marker, dispatcher + marker, 1)

    # 5) do_cmd_help 页脚按语言显示
    old_footer = '        c_put_str(TERM_L_WHITE, "\\243\\250\\260\\264\\310\\316\\322\\342\\274\\374\\243\\251", 23, 53);'
    new_footer = '''        if (sil_use_chinese)
            c_put_str(TERM_L_WHITE, "\\243\\250\\260\\264\\310\\316\\322\\342\\274\\374\\243\\251", 23, 53);
        else
            c_put_str(TERM_L_WHITE, "(press any key)", 23, 53);'''
    assert old_footer in s, 'help footer not found'
    s = s.replace(old_footer, new_footer, 1)

    # 6) 语言切换命令函数：插在 process_player_name 注释前
    marker2 = '/*\n * Process the player name and extract a clean "base name".'
    assert marker2 in s, 'process_player_name marker not found'
    func = '''/*
 * Save and quit so the launcher can restart the game in the other language.
 */
void do_cmd_switch_language(void)
{
    char path[1024];
    const char* home;
    FILE* f;

    /* The tutorial cannot be saved in deployment builds. */
    if (p_ptr->game_type != 0)
    {
        if (sil_use_chinese)
            msg_print(%s);
        else
            msg_print("The tutorial does not save progress. Exit the tutorial before switching language.");
        return;
    }

    /* Save the current game first. */
    do_cmd_save_game();

    /* Write a marker for the launcher. */
    home = getenv("HOME");
    if (!home)
        home = ".";
    path_build(path, sizeof(path), home, ".sil_lang_switch");
    f = fopen(path, "w");
    if (!f)
    {
        msg_print("Failed to write language switch marker.");
        return;
    }
    if (op_ptr->base_name[0])
        fprintf(f, "%%s\\n", op_ptr->base_name);
    else
        fprintf(f, "%%s\\n", op_ptr->full_name);
    fclose(f);

    /* Quit; the wrapper script will restart in the other language. */
    quit(NULL);
}

''' % c_lit('教程模式不保存进度，请先退出教程再切换语言。')
    s = s.replace(marker2, func + marker2, 1)

    open(FILES_C, 'w').write(s)
    print('patched files.c')

def patch_object1():
    s = open(OBJECT1).read()
    old = 'object_desc_str_macro(t, "");'
    assert s.count(old) == 6, s.count(old)
    repls = ['no more ', 'The ', 'an ', 'a ', 'no more ', 'The ']
    for r in repls:
        new = 'object_desc_str_macro(t, sil_use_chinese ? "" : "%s");' % r
        s = s.replace(old, new, 1)
    assert s.count(old) == 0

    old_plural = '''        if (*s == '~')
        {
            /* Chinese localization: no English plural suffix */
        }'''
    new_plural = '''        if (*s == '~')
        {
            if (!sil_use_chinese)
            {
                /* Add a plural if needed */
                if ((o_ptr->number != 1) && !(known && artefact_p(o_ptr)))
                {
                    char k = t[-1];

                    /* Hack -- "Cutlass-es" and "Torch-es" */
                    if ((k == 's') || (k == 'h'))
                        *t++ = 'e';

                    /* Add an 's' */
                    *t++ = 's';
                }
            }
        }'''
    assert old_plural in s, 'plural block not found'
    s = s.replace(old_plural, new_plural, 1)

    old_of = 'object_desc_str_macro(t, "\\xA1\\xA4");'
    new_of = 'object_desc_str_macro(t, sil_use_chinese ? "\\xA1\\xA4" : " of ");'
    assert old_of in s, 'of connector not found'
    s = s.replace(old_of, new_of, 1)

    open(OBJECT1, 'w').write(s)
    print('patched object1.c')

def patch_variable():
    s = open(VARIABLE).read()
    old = 'byte version_extra = VERSION_EXTRA;\n'
    assert old in s
    s = s.replace(old, old + '\n/* TRUE = Chinese UI, FALSE = original English UI (set from SIL_LANG). */\nbool sil_use_chinese = TRUE;\n', 1)
    open(VARIABLE, 'w').write(s)
    print('patched variable.c')

def patch_externs():
    s = open(EXTERNS).read()
    old = 'extern bool character_loaded;\n'
    assert old in s
    s = s.replace(old, old + 'extern bool sil_use_chinese;\n', 1)
    old2 = 'extern void do_cmd_help(void);\n'
    assert old2 in s
    s = s.replace(old2, old2 + 'extern void do_cmd_switch_language(void);\n', 1)
    open(EXTERNS, 'w').write(s)
    print('patched externs.h')

def patch_main():
    s = open(MAIN_C).read()
    old = 'int main(int argc, char* argv[])\n{\n    int i;\n'
    assert old in s
    new = '''int main(int argc, char* argv[])
{
    int i;

    {
        const char* lang = getenv("SIL_LANG");
        if (lang && (lang[0] == 'e' || lang[0] == 'E'))
            sil_use_chinese = FALSE;
    }
'''
    s = s.replace(old, new, 1)
    open(MAIN_C, 'w').write(s)
    print('patched main.c')

def patch_dungeon():
    s = open(DUNGEON).read()
    old = '''    /* Save and quit */
    case KTRL('X'):
    case KTRL('C'):
    {'''
    assert old in s
    new = '''    /* Switch language (save, quit, launcher restarts in the other language) */
    case KTRL('L'):
    {
        do_cmd_switch_language();
        break;
    }

    /* Save and quit */
    case KTRL('X'):
    case KTRL('C'):
    {'''
    s = s.replace(old, new, 1)
    open(DUNGEON, 'w').write(s)
    print('patched dungeon.c')

if __name__ == '__main__':
    patch_files()
    patch_object1()
    patch_variable()
    patch_externs()
    patch_main()
    patch_dungeon()
