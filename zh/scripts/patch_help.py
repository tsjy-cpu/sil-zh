#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 Sil-Q 的帮助界面（files.c 的 show_help_screen）替换为中文 GBK 版本。
输出仍为纯 ASCII 源码：中文以八进制转义写入字符串字面量。"""
import re, sys

SRC = '/sdcard/Download/DSH-Go/sil-src-tmp/files.c'
OUT = '/sdcard/Download/DSH-Go/sil-src-tmp/files.c'

def c_lit(s):
    """把 Unicode 字符串编码为 GBK 字节，再写成 C 字符串字面量。"""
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

TEMPLATE = r'''static void show_help_screen(int i)
{
    int row, col, col2;

    switch (i)
    {
    case 1:
    {
        row = 3;
        col = 3;
        col2 = 11;

        c_put_str(TERM_L_WHITE + TERM_SHADE, [[移动等]], 1, 2);

        c_put_str(TERM_WHITE, "7 8 9", 3, 3);
        c_put_str(TERM_SLATE, " \\|/ ", 4, 3);
        c_put_str(TERM_WHITE, "4 5 6", 5, 3);
        c_put_str(TERM_SLATE, "-", 5, 4);
        c_put_str(TERM_SLATE, "-", 5, 6);
        c_put_str(TERM_SLATE, " /|\\ ", 6, 3);
        c_put_str(TERM_WHITE, "1 2 3", 7, 3);

        c_put_str(TERM_SLATE, [[使用数字键或方向键]], 3, 11);
        c_put_str(TERM_SLATE, [[移动、攻击或开门]], 4, 11);
        c_put_str(TERM_SLATE, [[（可能需要 NumLock）]], 5, 11);
        c_put_str(TERM_SLATE, [[按 5 或 z 等待一回合（并搜索）]], 7, 11);

        row = 9;
        c_put_str(TERM_SLATE, [[按住 Shift 或按 . 连续移动]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 方向键 5 或 z 休息至痊愈]], row, 3);
        row += 2;

        c_put_str(TERM_SLATE, [[按住 Ctrl 或按 / 与方格互动：]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 挖通碎石/墙壁]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 关闭打开的门]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 撞开关闭的门]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 解除地面陷阱]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 解除/打开箱子，搜索骷髅]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 原地攻击怪物]], row, 3);
        row += 2;

        c_put_str(TERM_SLATE, [[与自己的方格互动还可：]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 拾取物品]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 使用楼梯/熔炉]], row, 3);
        row++;
        c_put_str(TERM_SLATE, [[  - 按 , 也可执行]], row, 3);

        row = 3;
        col = 52;

        c_put_str(TERM_L_WHITE + TERM_SHADE, [[杂项]], 1, 52);

        c_put_str(TERM_WHITE, "f F", row, 51);
        c_put_str(TERM_SLATE, [[从箭袋 1/2 射击]], row, 55);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, " a", row, 52);
        else
            c_put_str(TERM_WHITE, " s", row, 52);
        c_put_str(TERM_SLATE, [[歌唱]], row, 55);
        row++;
        c_put_str(TERM_WHITE, " S", row, 52);
        c_put_str(TERM_SLATE, [[潜行模式]], row, 55);
        row++;
        c_put_str(TERM_WHITE, " n", row, 52);
        c_put_str(TERM_SLATE, [[重复上一条命令]], row, 55);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, " 0", row, 52);
        else
            c_put_str(TERM_WHITE, " R", row, 52);
        c_put_str(TERM_SLATE, [[重复下一条命令]], row, 55);
        row += 2;
        c_put_str(TERM_WHITE, " l", row, 52);
        c_put_str(TERM_SLATE, [[查看（物品）]], row, 55);
        row++;
        c_put_str(TERM_WHITE, " L", row, 52);
        c_put_str(TERM_SLATE, [[查看（周围）]], row, 55);
        row++;
        c_put_str(TERM_WHITE, " M", row, 52);
        c_put_str(TERM_SLATE, [[显示本层地图]], row, 55);
        row += 2;
        c_put_str(TERM_WHITE, " m", row, 52);
        c_put_str(TERM_SLATE, [[主菜单]], row, 55);
        row++;
        c_put_str(TERM_WHITE, "Tab", row, 51);
        c_put_str(TERM_SLATE, [[显示能力界面]], row, 55);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, " C", row, 52);
        else
            c_put_str(TERM_WHITE, " @", row, 52);
        c_put_str(TERM_SLATE, [[显示角色卡]], row, 55);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, " =", row, 52);
        else
            c_put_str(TERM_WHITE, " O", row, 52);
        c_put_str(TERM_SLATE, [[设置选项]], row, 55);
        row += 2;
        c_put_str(TERM_WHITE, "^s", row, 52);
        c_put_str(TERM_SLATE, [[保存]], row, 55);
        row++;
        c_put_str(TERM_WHITE, "^x", row, 52);
        c_put_str(TERM_SLATE, [[保存并退出]], row, 55);
        row++;
        c_put_str(TERM_WHITE, " Q", row, 52);
        c_put_str(TERM_SLATE, [[放弃当前游戏]], row, 55);
        row++;

        break;
    }
    case 2:
    {
        row = 3;
        col = 3;

        c_put_str(TERM_L_WHITE + TERM_SHADE, [[地形]], 1, 2);

        if (hybrid_walls)
        {
            c_put_str(TERM_L_WHITE + (MAX_COLORS * BG_DARK), "#", row, col);
        }
        else if (solid_walls)
        {
            c_put_str(TERM_L_WHITE + (MAX_COLORS * BG_SAME), "#", row, col);
        }
        else
        {
            c_put_str(TERM_L_WHITE, "#", row, col);
        }
        c_put_str(TERM_WHITE, [[墙]], row, col + 2);
        row++;
        c_put_str(TERM_WHITE + (MAX_COLORS * BG_SAME), "%", row, col);
        c_put_str(TERM_WHITE, [[石英矿脉]], row, col + 2);
        row++;
        c_put_str(TERM_SLATE, ":", row, col);
        c_put_str(TERM_WHITE, [[碎石]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "+", row, col);
        c_put_str(TERM_WHITE, [[关闭的门]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "'", row, col);
        c_put_str(TERM_WHITE, [[打开的门]], row, col + 2);
        row++;
        c_put_str(TERM_L_GREEN, "+", row, col);
        c_put_str(TERM_L_BLUE, "+", row, col + 1);
        c_put_str(TERM_VIOLET, "+", row, col + 2);
        c_put_str(TERM_WHITE, [[守卫之门]], row, col + 4);
        row++;
        c_put_str(TERM_L_WHITE, ">", row, col);
        c_put_str(TERM_WHITE, [[下楼楼梯]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "<", row, col);
        c_put_str(TERM_WHITE, [[上楼楼梯]], row, col + 2);
        row++;
        c_put_str(TERM_SLATE, "0", row, col);
        c_put_str(TERM_WHITE, [[熔炉]], row, col + 2);
        row++;
        c_put_str(TERM_YELLOW, "^", row, col);
        c_put_str(TERM_WHITE, [[陷阱]], row, col + 2);
        row++;
        c_put_str(TERM_L_GREEN, ";", row, col);
        c_put_str(TERM_WHITE, [[守卫符文]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, ".", row, col);
        c_put_str(TERM_WHITE, [[空地]], row, col + 2);
        row++;

        row = 3;
        col = 27;

        c_put_str(TERM_L_WHITE + TERM_SHADE, [[物品]], 1, 26);

        c_put_str(TERM_L_WHITE, "| ", row, col);
        c_put_str(TERM_WHITE, [[剑]], row, col + 2);
        row++;
        c_put_str(TERM_SLATE, "/ ", row, col);
        c_put_str(TERM_WHITE, [[斧与长柄武器]], row, col + 2);
        row++;
        c_put_str(TERM_UMBER, "\\ ", row, col);
        c_put_str(TERM_WHITE, [[钝器]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "( ", row, col);
        c_put_str(TERM_WHITE, [[软甲]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "[ ", row, col);
        c_put_str(TERM_WHITE, [[锁甲]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, ") ", row, col);
        c_put_str(TERM_WHITE, [[盾牌]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "] ", row, col);
        c_put_str(TERM_WHITE, [[其他护甲]], row, col + 2);
        row++;
        c_put_str(TERM_RED, "= ", row, col);
        c_put_str(TERM_WHITE, [[戒指]], row, col + 2);
        row++;
        c_put_str(TERM_ORANGE, "\" ", row, col);
        c_put_str(TERM_WHITE, [[护身符]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "~ ", row, col);
        c_put_str(TERM_WHITE, [[光源]], row, col + 2);
        row++;
        c_put_str(TERM_UMBER, "} ", row, col);
        c_put_str(TERM_WHITE, [[弓]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "- ", row, col);
        c_put_str(TERM_WHITE, [[箭]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, ", ", row, col);
        c_put_str(TERM_WHITE, [[食物]], row, col + 2);
        row++;
        c_put_str(TERM_L_BLUE, "! ", row, col);
        c_put_str(TERM_WHITE, [[药水]], row, col + 2);
        row++;
        c_put_str(TERM_UMBER, "_ ", row, col);
        c_put_str(TERM_WHITE, [[法杖]], row, col + 2);
        row++;
        c_put_str(TERM_L_UMBER, "? ", row, col);
        c_put_str(TERM_WHITE, [[乐器]], row, col + 2);
        row++;
        c_put_str(TERM_YELLOW, "! ", row, col);
        c_put_str(TERM_WHITE, [[油瓶]], row, col + 2);
        row++;

        row = 3;
        col = 52;

        c_put_str(TERM_L_WHITE + TERM_SHADE, [[物品命令]], 1, 51);

        if (angband_keyset)
            c_put_str(TERM_WHITE, "U", row, col);
        else
            c_put_str(TERM_WHITE, "u", row, col);
        c_put_str(TERM_SLATE, [[使用]], row, col + 2);
        row++;
        c_put_str(TERM_WHITE, "d", row, col);
        c_put_str(TERM_SLATE, [[丢弃]], row, col + 2);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, "I", row, col);
        else
            c_put_str(TERM_WHITE, "x", row, col);
        c_put_str(TERM_SLATE, [[查看]], row, col + 2);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, "v", row, col);
        else
            c_put_str(TERM_WHITE, "t", row, col);
        c_put_str(TERM_SLATE, [[投掷]], row, col + 2);
        row++;
        if (angband_keyset)
            c_put_str(TERM_WHITE, "^v", row, col - 1);
        else
            c_put_str(TERM_WHITE, "^t", row, col - 1);
        c_put_str(TERM_SLATE, [[投掷（自动瞄准）]], row, col + 2);
        row++;
        c_put_str(TERM_WHITE, "k", row, col);
        c_put_str(TERM_SLATE, [[销毁]], row, col + 2);
        row++;
        c_put_str(TERM_WHITE, "{", row, col);
        c_put_str(TERM_SLATE, [[题字]], row, col + 2);
        row++;

        break;
    }

    case 3:
    {
        row = 3;
        col = 3;

        c_put_str(TERM_L_DARK + TERM_SHADE, [[其他]], 1, 2);

        c_put_str(TERM_L_WHITE, "i", row, col);
        c_put_str(TERM_L_DARK, [[显示背包]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "e", row, col);
        c_put_str(TERM_L_DARK, [[显示已装备物品]], row, col + 2);
        row++;
        row++;
        c_put_str(TERM_L_WHITE, "g", row, col);
        c_put_str(TERM_L_DARK, [[拾取]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "w", row, col);
        c_put_str(TERM_L_DARK, [[穿戴/持握]], row, col + 2);
        row++;
        if (angband_keyset)
            c_put_str(TERM_L_WHITE, "t", row, col);
        else
            c_put_str(TERM_L_WHITE, "r", row, col);
        c_put_str(TERM_L_DARK, [[卸下]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "E", row, col);
        c_put_str(TERM_L_DARK, [[吃食物]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "q", row, col);
        c_put_str(TERM_L_DARK, [[喝药水]], row, col + 2);
        row++;
        if (angband_keyset)
            c_put_str(TERM_L_WHITE, "u", row, col);
        else
            c_put_str(TERM_L_WHITE, "a", row, col);
        c_put_str(TERM_L_DARK, [[激活法杖]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "p", row, col);
        c_put_str(TERM_L_DARK, [[演奏乐器]], row, col + 2);
        row++;
        row++;

        c_put_str(TERM_L_WHITE, "o", row, col);
        c_put_str(TERM_L_DARK, [[打开门/箱子]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "c", row, col);
        c_put_str(TERM_L_DARK, [[关门]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "b", row, col);
        c_put_str(TERM_L_DARK, [[撞门]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "D", row, col);
        c_put_str(TERM_L_DARK, [[解除陷阱]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "T", row, col);
        c_put_str(TERM_L_DARK, [[挖掘]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, ">", row, col);
        c_put_str(TERM_L_DARK, [[下楼]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "<", row, col);
        c_put_str(TERM_L_DARK, [[上楼]], row, col + 2);
        row++;
        c_put_str(TERM_L_WHITE, "0", row, col);
        c_put_str(TERM_L_DARK, [[打造物品]], row, col + 2);
        row++;

        row = 3;
        col = 34;

        c_put_str(TERM_L_DARK + TERM_SHADE, [[高级]], 1, 34);

        c_put_str(TERM_L_WHITE, " :", row, col);
        c_put_str(TERM_L_DARK, [[写笔记]], row, col + 3);
        row++;
        c_put_str(TERM_L_WHITE, " )", row, col);
        c_put_str(TERM_L_DARK, [[保存屏幕截图]], row, col + 3);
        row++;
        row++;
        if (angband_keyset)
            c_put_str(TERM_L_WHITE, " @", row, col);
        else
            c_put_str(TERM_L_WHITE, " $", row, col);
        c_put_str(TERM_L_DARK, [[设置宏]], row, col + 3);
        row++;
        c_put_str(TERM_L_WHITE, " &", row, col);
        c_put_str(TERM_L_DARK, [[设置颜色]], row, col + 3);
        row++;
        row++;
        c_put_str(TERM_L_WHITE, "^p", row, col);
        c_put_str(TERM_L_DARK, [[显示之前的信息]], row, col + 3);
        row++;
        c_put_str(TERM_L_WHITE, "^r", row, col);
        c_put_str(TERM_L_DARK, [[重绘屏幕]], row, col + 3);
        row++;
        c_put_str(TERM_L_WHITE, "^e", row, col);
        c_put_str(TERM_L_DARK, [[切换窗口中的背包/装备显示]], row, col + 3);
        row++;
        c_put_str(TERM_L_WHITE, " V", row, col);
        c_put_str(TERM_L_DARK, [[版本信息]], row, col + 3);
        row++;

        row = 16;
        col = 35;
        col2 = 43;

        c_put_str(TERM_L_DARK + TERM_SHADE, [[hjkl 移动]], 14, 34);

        c_put_str(TERM_L_WHITE, "y k u", row, col);
        c_put_str(TERM_L_DARK, " \\|/ ", row + 1, col);
        c_put_str(TERM_L_WHITE, "h z l", row + 2, col);
        c_put_str(TERM_L_DARK, "-", row + 2, col + 1);
        c_put_str(TERM_L_DARK, "-", row + 2, col + 3);
        c_put_str(TERM_L_DARK, " /|\\ ", row + 3, col);
        c_put_str(TERM_L_WHITE, "b j n", row + 4, col);

        c_put_str(TERM_L_DARK, [[如果启用了 hjkl 移动选项]], row, col2);
        c_put_str(TERM_L_DARK, [[这些键即可移动]], row + 1, col2);
        c_put_str(TERM_L_DARK, [[按 Shift 奔跑]], row + 3, col2);
        c_put_str(TERM_L_DARK, [[按 Ctrl 使用底层按键命令]], row + 4, col2);

        break;
    }
    }
}
'''

def main():
    data = open(SRC, 'r', encoding='utf-8', errors='strict').read()
    start = data.index('static void show_help_screen(int i)')
    end = data.index('/*\n * Peruse the On-Line-Help\n */', start)
    new_fn = TEMPLATE
    new_fn = re.sub(r'\[\[(.+?)\]\]', lambda m: c_lit(m.group(1)), new_fn)
    data = data[:start] + new_fn + '\n' + data[end:]
    # 翻译帮助页脚提示
    old = 'c_put_str(TERM_L_WHITE, "(press any key)", 23, 53);'
    if old in data:
        data = data.replace(old, 'c_put_str(TERM_L_WHITE, ' + c_lit('（按任意键）') + ', 23, 53);')
        print('patched press-any-key')
    else:
        print('WARN: press-any-key not found')
    open(OUT, 'w', encoding='ascii').write(data)
    print('written', OUT, 'bytes', len(data))

if __name__ == '__main__':
    main()
