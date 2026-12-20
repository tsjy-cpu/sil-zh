#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 Sil-Q 运行时界面翻译表 ui_zh.c。

- 从源码提取传给消息/描述函数和静态显示函数的字符串
- 用离线模型翻译，保护 % 格式占位符与换行/制表符
- 输出 C 文件：消息表 ui_msg_table、静态界面表 ui_ui_table
"""
import os, re, json, sys, importlib.util

BASE = '/root/test/tome2-zh'
SRC = '/sdcard/Download/DSH-Go/sil-src-all'
OUT_C = '/sdcard/Download/DSH-Go/sil-src-tmp/ui_zh.c'
CACHE = BASE + '/sil_ui_cache.json'
SEG_CACHE = BASE + '/sil_ui_seg_cache.json'

spec = importlib.util.spec_from_file_location('ex', BASE + '/extract_ui_strings2.py')
ex = importlib.util.module_from_spec(spec); spec.loader.exec_module(ex)

spec2 = importlib.util.spec_from_file_location('h1', BASE + '/translate_help.py')
h1 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(h1)

MSG_FUNCS = {'msg_print', 'msg_format', 'msg_print_aux'}
UI_FUNCS = {'Term_putstr', 'Term_addstr', 'c_put_str', 'put_str', 'prt', 'note'}


# text_out()/text_out_c() 完整句子（desc 表）
DESC_OVERRIDES = {
    # 怪物知识界面（monster1.c）
    '%^s breeds explosively.  ': '%^s繁殖极快。  ',
    '%^s cannot be critically hit.  ': '%^s不会被暴击。  ',
    '%^s does not deign to pursue you.  ': '%^s不屑于追赶你。  ',
    '%^s has no physical attacks.  ': '%^s没有物理攻击。  ',
    '%^s is a servant of the dark.  ': '%^s是黑暗的仆从。  ',
    '%^s is mindless.  ': '%^s没有心智。  ',
    '%^s is resistant to critical hits.  ': '%^s对暴击有抗性。  ',
    '%^s is surrounded by shimmering haze of ever changing elements (%dd%d).  ':
        '%^s被不断变幻元素的闪耀雾气环绕（%dd%d）。  ',
    '%^s is unintelligent.  ': '%^s缺乏智慧。  ',
    '%^s is very difficult to see.  ': '%^s极难被看见。  ',
    '%^s regenerates quickly.  ': '%^s回复很快。  ',
    '%^s sometimes appears in groups.  ': '%^s有时成群出现。  ',
    '%^s usually appears in groups.  ': '%^s通常成群出现。  ',
    '%^s usually appears with escorts.  ': '%^s通常有护卫随行。  ',
    '%^s usually appears with many escorts.  ': '%^s通常有许多护卫随行。  ',
    'Nothing is known about %s attack.  ': '关于%s的攻击方式一无所知。  ',
    'The note here reads:\n\n': '字条上写着：\n\n',
    'You are yet to encounter one.  ': '你尚未遇见过一个。  ',
    'You are yet to encounter this foe.  ': '你尚未遇见过这个敌人。  ',
    'You have encountered %d of these creatures, ': '你遇见过 %d 个这种生物，',
    'You have encountered %d.  ': '你遇见过 %d 个。  ',
    'You have encountered none of these creatures, ': '你从未见过这种生物，',
    'You have encountered this foe.  ': '你遇见过这个敌人。  ',
    'You have slain %d of the %d you have encountered.  ': '在你遇见的 %d 个当中，你已杀死 %d 个。  ',
    'You have slain this foe.  ': '你杀死了这个敌人。  ',
    'and it is not known to have been defeated.  ': '且从未有人击败过它。  ',
    # 高分榜/墓碑（files.c display_single_score / print_tomb）
    'Names of the Fallen': '陨落者名单',
    '               Names of the Fallen': '               陨落者名单',
    '               Escaped the iron hells': '               逃出了钢铁地狱',
    ' and brought back the light of Valinor': '，并带回了维林诺之光',
    ' empty-handed': '，两手空空',
    "               Lives still, deep within Angband's vaults": '               仍活着，深居安格班地库',
    '               Slain by %s': '               死于%s',
    ' during a daring escape': '，倒在了大胆逃亡途中',
    '               after %s turns.': '               历经 %s 回合。',
    '               after %s turns.  (%s)': '               历经 %s 回合。  (%s)',
    '%3d. %5s ft  %s of %s': '%3d. %5s 英尺  %s，%s家族',
    '     %5s ft  %s of %s': '     %5s 英尺  %s，%s家族',
    ', who defeated Morgoth in his dark halls': '，他在黑暗殿堂中击败了魔苟斯',
    ', who freed a Silmaril': '，他夺回了一颗精灵宝钻',
    ', who freed two Silmarils': '，他夺回了两颗精灵宝钻',
    ', who freed all three Silmarils': '，他夺回了全部三颗精灵宝钻',
    ', who freed suspiciously many Silmarils': '，他夺回的精灵宝钻多得令人生疑',
    '(from position %d)': '（从第 %d 名起）',
    'You have been slain': '你已阵亡',
    'You have escaped': '你已逃脱',
    'You have escaped and kept your oath': '你已逃脱，并信守了誓言',
    # 知识界面（cmd4.c）
    'Knowledge - Artefacts': '知识 - 神器',
    'Knowledge - Monsters': '知识 - 怪物',
    'Knowledge - Objects': '知识 - 物品',
    'Knowledge - Kills': '知识 - 击杀',
    'Sym   Kills': '符号  击杀数',
    'Idx': '索引',
    'Dep': '深度',
    'Rar': '稀有度',
    'Kill counts': '击杀统计',
    'People': '人类',
    'Plants': '植物',
    'Uniques': '唯一生物',
    'Bats & Birds': '蝙蝠与鸟类',
    'Canines': '犬类',
    'Young Dragons': '幼龙',
    'Great Dragons': '巨龙',
    'Felines': '猫科',
    'Giants': '巨人',
    'Horrors': '恐魔',
    'Insects': '昆虫',
    'Young Spiders': '幼蛛',
    'Spiders': '蜘蛛',
    'Nameless Things': '无名之物',
    'Orcs': '半兽人',
    'Raukar': '劳卡',
    'Serpents': '蛇类',
    'Ancient Serpents': '远古巨蛇',
    'Trolls': '巨魔',
    'Vampires': '吸血鬼',
    'Valar': '维拉',
    'Creeping Shadows': '潜行暗影',
    'Wights and Wraiths': '尸妖与幽魂',
    'Herbs': '草药',
    'Potions': '药水',
    'Rings': '戒指',
    'Amulets': '护身符',
    'Staves': '法杖',
    'Horns': '号角',
    'Swords': '剑',
    'Axes & Polearms': '斧与长柄武器',
    'Blunt Weapons': '钝器',
    'Diggers': '挖掘工具',
    'Light Sources': '光源',
    'Soft Armour': '轻型护甲',
    'Mail': '锁甲',
    'Shields': '盾牌',
    'Cloaks': '斗篷',
    'Gloves': '手套',
    'Helms': '头盔',
    'Crowns': '王冠',
    'Boots': '靴子',
    'Chests': '箱子',
    # 逃脱/自杀/笔记等
    'You escaped the Iron Hells on %s.': '你在 %s 逃出了钢铁地狱。',
    'You returned empty handed.': '你两手空空地归来。',
    "You brought back a Silmaril from Morgoth's crown!":
        '你从魔苟斯的铁冠上带回了一颗精灵宝钻！',
    "You brought back two Silmarils from Morgoth's crown!":
        '你从魔苟斯的铁冠上带回了两颗精灵宝钻！',
    "You brought back all three Silmarils from Morgoth's crown!":
        '你从魔苟斯的铁冠上带回了全部三颗精灵宝钻！',
    'You brought back so many Silmarils that people should be suspicious!':
        '你带回了太多精灵宝钻，多得令人生疑！',
    'You kept your oath to the very end.': '你始终不渝地信守着誓言。',
    'You will be remembered always as a shameful oathbreaker.':
        '你将永远作为可耻的背誓者被人铭记。',
    'This will destroy the current character: are you sure? ':
        '这将彻底销毁当前角色：确定吗？ ',
    "Please verify ABORTING by typing the '@' sign: ":
        "请输入 '@' 字符确认要中止： ",
    'Examine which item? ': '检视哪件物品？ ',
    'You have nothing to examine.': '你没有可以检视的物品。',
    'You must choose a name.': '你必须选择一个名字。',
    # 怪物经验句子（monster1.c describe_monster_exp；text_out format/直接字面量）
    'Encountering another would be worth': '遭遇另一个将会值得',
    'Encountering one would be worth': '遭遇一个将会值得',
    'Killing another would be worth': '杀死另一个将会值得',
    'Killing one would be worth': '杀死一个将会值得',
    'Encountering %s was worth': '遭遇%s曾值得',
    'Encountering %s would be worth': '遭遇%s将会值得',
    'Killing %s was worth': '杀死%s曾值得',
    'Killing %s would be worth': '杀死%s将会值得',
    ' %ld experience.  ': ' %ld 经验。  ',
    ' %ld.  ': ' %ld。  ',
    'Death': '死亡',
    'ripe old age': '寿终正寝',
    'own hand': '自己之手',
    'their own hand': '自己的手',
}

# 人工校正：高频短标签与关键术语
OVERRIDES = {
    # 主菜单
    'a) Tutorial': 'a) 教程',
    'b) New character': 'b) 新角色',
    'c) Open saved character': 'c) 读取存档',
    'd) Quit': 'd) 退出',
    'Resurrecting a character is a form of cheating.': '复活角色是一种作弊行为。',
    'You cannot get a high score with this character.': '使用此角色不会获得高分。',
    # 角色创建
    'Character Creation:': '角色创建：',
    'Arrow keys navigate the menu    Enter select the current menu item':
        '方向键选择菜单    回车确认当前选项',
    '         * random menu item       ESC restart the character':
        '         * 随机选项       ESC 重新开始角色',
    '         = game options             q quit':
        '         = 游戏选项             q 退出',
    'Arrow keys': '方向键',
    'Enter': '回车',
    'Space': '空格',
    # HUD / 属性
    'Str ': '力量',
    'Dex ': '敏捷',
    'Con ': '体质',
    'Gra ': '优雅',
    'strength': '力量',
    'dexterity': '敏捷',
    'constitution': '体质',
    'grace': '优雅',
    'Exp ': '经验',
    'Health': '生命',
    'Health      ': '生命        ',
    'Hth        ': '生命       ',
    'Voice': '嗓音',
    'Voice       ': '嗓音        ',
    'Vce         ': '嗓音        ',
    'Name': '姓名',
    'Race': '种族',
    'House': '家族',
    # 常见界面词
    'Options': '选项',
    'Quit': '退出',
    'Save': '保存',
    'Cancel': '取消',
    'Yes': '是',
    'No': '否',
    'Tutorial': '教程',
    'New character': '新角色',
    'Open saved character': '读取存档',
    'Game options': '游戏选项',
    'press any key': '按任意键',
    '(press any key)': '（按任意键）',
    'Press any key': '按任意键',
    'Press any key.': '按任意键。',
    # 技能缩写/全称
    'Mel': '近战', 'Arc': '弓术', 'Evn': '闪避', 'Stl': '潜行',
    'Per': '感知', 'Wil': '意志', 'Cmt': '锻造', 'Sng': '歌唱',
    'Melee': '近战', 'Archery': '弓术', 'Evasion': '闪避', 'Stealth': '潜行',
    'Perception': '感知', 'Will': '意志', 'Smithing': '锻造', 'Song': '歌唱',
    'Bows': '弓', 'Bow': '弓', 'Arrows': '箭矢',
    'bow mastery         ': '弓术',
    'bow proficiency        ': '弓的熟练程度',
    'Your constitution returns to normal.': '你的体质恢复正常了',
    'Your dexterity returns to normal.': '你的敏捷恢复正常了',
    'Your grace returns to normal.': '你的优雅恢复正常了',
    'Your strength returns to normal.': '你的力量恢复正常了',
    'Your perception returns to normal.': '你的感知恢复正常了',
    # 主菜单欢迎诗
    '  The world was young, the mountains green,            ':
        '  那时世界尚年轻，山峦青翠，',
    '     No stain yet on the moon was seen...              ':
        '     月尚无瑕，清辉初现……',
    'Welcome to Sil, a game of adventure set                ':
        '欢迎来到 Sil，一段冒险故事，',
    '  in the First Age of Middle-earth,                    ':
        '  始于中土的第一纪元，',
    '    when the world still rang with elven song          ':
        '    那时世界仍回荡着精灵之歌，',
    '      and gleamed with dwarven mail.                   ':
        '      闪耀着矮人的甲胄。',
    'Walk the dark halls of Angband.                        ':
        '行走在安格班的黑暗厅堂，',
    '  Slay creatures black and fell.                       ':
        '  斩杀漆黑堕落的怪物，',
    "    Wrest a shining Silmaril from Morgoth's iron crown.":
        '    从魔苟斯的铁冠上夺下一颗璀璨的精灵宝钻。',
    # 加载提示
    '[Initializing array sizes...]': '[初始化数组大小...]',
    '[Initializing arrays... (features)]': '[初始化数组...（地形）]',
    '[Initializing arrays... (objects)]': '[初始化数组...（物品）]',
    '[Initializing arrays... (abilities)]': '[初始化数组...（能力）]',
    '[Initializing arrays... (artefacts)]': '[初始化数组...（神器）]',
    '[Initializing arrays... (special items)]': '[初始化数组...（特殊物品）]',
    '[Initializing arrays... (monsters)]': '[初始化数组...（怪物）]',
    '[Initializing arrays... (vaults)]': '[初始化数组...（宝库）]',
    '[Initializing arrays... (histories)]': '[初始化数组...（背景）]',
    '[Initializing arrays... (races)]': '[初始化数组...（种族）]',
    '[Initializing arrays... (houses)]': '[初始化数组...（家族）]',
    '[Initializing arrays... (flavors)]': '[初始化数组...（材质）]',
    '[Initializing arrays... (other)]': '[初始化数组...（其他）]',
    '[Initializing arrays... (alloc)]': '[初始化数组...（分配）]',
    '[Loading basic user pref file...]': '[加载基本用户配置文件...]',
    '[Initializing Random Artefact Tables...]': '[初始化随机神器表...]',
    'Loading a 1.5.1 savefile...': '正在读取 1.5.1 存档...',
    'Restoring Dungeon... Please wait...': '恢复地下城... 请稍候...',
    'Saving game...': '正在保存游戏...',
    'Saving game... done.': '保存完成。',
    'Saving game... failed!': '保存失败！',
}

EXTRA_UI = {
    'Str ', 'Dex ', 'Con ', 'Gra ',
    'strength', 'dexterity', 'constitution', 'grace',
    'Hth        ', 'Vce         ', 'Health      ', 'Voice       ', 'Exp ',
    'Mel', 'Arc', 'Evn', 'Stl', 'Per', 'Wil', 'Cmt', 'Sng',
    'Melee', 'Archery', 'Evasion', 'Stealth', 'Perception', 'Will', 'Smithing', 'Song',
}

# 设置界面（cmd4.c do_cmd_options_aux / option_desc）
SETTINGS_OVERRIDES = {
    # 页面标题/菜单
    'Options': '选项',
    'Interface Options': '界面选项',
    'Visual Options': '视觉选项',
    'Challenge Options': '挑战选项',
    'Debugging Options': '调试选项',
    'a) Interface Options': 'a) 界面选项',
    'b) Visual Options': 'b) 视觉选项',
    'c) Challenge Options': 'c) 挑战选项',
    'd) Load a \'Pref\' File': 'd) 读取 Pref 配置文件',
    'e) Append Options to a \'Pref\' File': 'e) 将选项追加到 Pref 配置文件',
    'f) Return to Game': 'f) 返回游戏',
    'g) Debugging Options': 'g) 调试选项',
    # 取值与特殊行
    'yes': '是',
    'no ': '否 ',
    'Delay factor for animation (0 to 9)': '动画延迟系数（0 到 9）',
    'Hitpoint warning threshold (0% to 90%)': '生命警告阈值（0% 到 90%）',
    'Challenge Options can only be altered during character creation':
        '挑战选项只能在角色创建时修改',
    'or on the very first turn': '或在第一回合修改',
    '(direction keys to set, Return/Escape to accept)':
        '（方向键设置，回车/ESC 接受）',
    '(press Return to go back)': '（按回车返回）',
    '(Escape to cancel)': '（按 Escape 取消）',
    'File: ': '文件：',
    'Failed!': '失败！',
    'Done.': '完成。',
    # option_desc 43 条
    'Move with hjkl etc. (use ^ for underlying keys)':
        '使用 hjkl 等键移动（按住 ^ 使用底层按键）',
    "Dismiss '-more-' and 'y/n' prompts with any key":
        "按任意键关闭 '-more-' 和 'y/n' 提示",
    'Use a keyset more closely based on Angband':
        '使用更接近 Angband 的按键布局',
    'Stop singing when you use the rest command':
        '使用休息命令时停止歌唱',
    'Forgo bonus attacks on non-alert enemies':
        '放弃对未警觉敌人的额外攻击',
    'Audible beep (on errors/warnings)': '错误/警告时发出提示音',
    'Highlight the player with the cursor': '用光标高亮玩家',
    'Highlight the target with the cursor': '用光标高亮目标',
    'Highlight sleeping and unwary creatures': '高亮睡眠和未警觉的生物',
    'Display walls as solid blocks': '将墙壁显示为实心方块',
    'Display walls as semi-solid': '将墙壁显示为半实心',
    'Faster display while running': '奔跑时加快画面刷新',
    'Center map continuously (very slow)': '持续居中地图（非常慢）',
    'Avoid centering while running': '奔跑时避免地图居中',
    "Automatically dismiss '-more-' messages":
        "自动关闭 '-more-' 消息",
    'Know all monster info': '知晓所有怪物信息',
    'Automatically display drop-down lists': '自动显示下拉列表',
    'Use the Escape key to access the main menu':
        '按 Escape 键进入主菜单',
    'Display a mark when something gets hit': '有东西被击中时显示标记',
    'Disconnected stairs': '楼梯不连通',
    'Straight down (no up stairs until endgame)':
        '一路向下（终局前没有上楼楼梯）',
    'No artefacts': '没有神器',
    'Fixed XP - gain 50K at start and nothing after':
        '固定经验——开局获得 50K，之后不再获得',
    'Debug: Peek into object creation': '调试：查看物品生成',
    'Debug: Peek into monster creation': '调试：查看怪物生成',
    'Debug: Peek into dungeon creation': '调试：查看地下城生成',
    'Debug: Peek into something else': '调试：查看其他生成',
    'Debug: Know complete monster info': '调试：知晓完整怪物信息',
    'Debug: Allow player to avoid death': '调试：允许玩家避免死亡',
    'Debug: Continually display all monsters': '调试：持续显示所有怪物',
    'Debug: Continually display noise levels': '调试：持续显示噪音等级',
    'Debug: Continually display scent levels': '调试：持续显示气味等级',
    'Debug: Continually display light levels': '调试：持续显示光照等级',
    'Debug: Show all skill rolls': '调试：显示所有技能检定',
    "Debug: Don't allow monsters to move": '调试：禁止怪物移动',
    'Score: Peek into object creation': '计分：查看物品生成',
    'Score: Peek into monster creation': '计分：查看怪物生成',
    'Score: Peek into dungeon creation': '计分：查看地下城生成',
    'Score: Peek into something else': '计分：查看其他生成',
    'Score: Know complete monster info': '计分：知晓完整怪物信息',
    'Score: Allow player to avoid death': '计分：允许玩家避免死亡',
}
OVERRIDES.update(SETTINGS_OVERRIDES)
EXTRA_UI |= set(SETTINGS_OVERRIDES.keys())
OVERRIDES.update(DESC_OVERRIDES)
EXTRA_UI |= set(DESC_OVERRIDES.keys())

NO_TRANSLATE = {
    # 角色信息底部提示行：按用户要求保留英文原版
    'notes   change name   save to a file   abilities   increase skills   ESC',
    # 知识界面底部提示行：整句翻译会与分段高亮覆盖输出冲突，保持英文原版
    '<dir>   recall   ESC',
    '<dir>',
    'recall',
}

TOKEN_RE = re.compile(r"(%[-+#0-9.*^']*(?:hh|h|ll|l|L|z|j|t)?[a-zA-Z%]|\n|\r|\t)")

def split_segments(s):
    parts = TOKEN_RE.split(s)
    return parts

def has_letters(s):
    return bool(re.search(r'[A-Za-z]', s))

def collapse_repeats(s):
    """折叠机翻产生的重复短语，例如 "呼吸 呼吸 呼吸 ..." """
    s = s.strip()
    if not s:
        return s
    words = s.split(' ')
    n = len(words)
    if n >= 3:
        for k in range(1, n // 2 + 1):
            if n % k == 0:
                block = words[:k]
                if all(words[i:i+k] == block for i in range(0, n, k)):
                    return ' '.join(block)
    # 无空格重复
    for unit_len in range(1, min(20, len(s) // 2) + 1):
        unit = s[:unit_len]
        if unit and s == unit * (len(s) // unit_len):
            return unit
    return s

def load_json(path, default):
    if os.path.exists(path):
        return json.load(open(path))
    return default

def c_lit(s):
    b = s.encode('gbk', errors='replace')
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
        elif byte < 32 or byte == 127:
            out.append('\\%03o' % byte)
        else:
            out.append(chr(byte))
    out.append('"')
    return ''.join(out)

def translate_all(candidates, cache, seg_cache, T):
    # 1) collect unique segments needing translation
    todo = []
    todo_set = set()
    for s in candidates:
        if s in cache:
            continue
        parts = split_segments(s)
        for i in range(0, len(parts), 2):
            seg = parts[i]
            core = seg.strip(' ')
            if core and has_letters(core) and core not in seg_cache and core not in todo_set:
                todo.append(core); todo_set.add(core)
    print('unique segments to translate:', len(todo), flush=True)
    ROUND = 200
    for st in range(0, len(todo), ROUND):
        batch = todo[st:st + ROUND]
        res = T.translate_many(batch)
        for src, zh in zip(batch, res):
            if zh:
                zh = h1.clean_out(zh)
                zh = zh.replace('%', '％')
                zh = collapse_repeats(zh)
                if zh:
                    seg_cache[src] = zh
        json.dump(seg_cache, open(SEG_CACHE, 'w'), ensure_ascii=False)
        print('translated segments', st + len(batch), '/', len(todo), flush=True)

    # 2) assemble full translations
    for s in candidates:
        if s in cache:
            continue
        if s in OVERRIDES:
            cache[s] = OVERRIDES[s]
            continue
        parts = split_segments(s)
        changed = False
        for i in range(0, len(parts), 2):
            seg = parts[i]
            lead_len = len(seg) - len(seg.lstrip(' '))
            trail_len = len(seg) - len(seg.rstrip(' '))
            core = seg.strip(' ')
            if not core:
                continue
            zh = seg_cache.get(core, core)
            if zh != core:
                changed = True
            parts[i] = ' ' * lead_len + zh + ' ' * trail_len
        zh = ''.join(parts)
        # 格式占位符序列必须一致
        if re.findall(TOKEN_RE, zh) != re.findall(TOKEN_RE, s):
            zh = s
        if zh == s:
            zh = s  # 仍写入，便于未来调整；也可以跳过
        cache[s] = zh
    json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)
    print('assembled', len(candidates), 'entries', flush=True)

def extract_sets():
    msg = set(); ui = set()
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.c'):
            continue
        text = open(os.path.join(SRC, f), encoding='latin-1').read()
        for fn, args in ex.find_calls(text):
            for b in ex.extract_literals(args):
                try:
                    s = b.decode('ascii')
                except UnicodeDecodeError:
                    continue
                if not ex.is_candidate(s):
                    continue
                if fn in MSG_FUNCS:
                    msg.add(s)
                elif fn in UI_FUNCS:
                    ui.add(s)
    return sorted(msg), sorted(ui)

def write_table(name, entries):
    lines = []
    lines.append('static const ui_zh_entry %s[] = {' % name)
    for en, zh in entries:
        lines.append('    { %s, %s },' % (c_lit(en), c_lit(zh)))
    lines.append('};')
    return '\n'.join(lines)

def lookup_fn(name, table):
    return '''const char* %s(const char* s)
{
    if (!sil_use_chinese || !s)
        return s;
    {
        int lo = 0;
        int hi = (int)(sizeof(%s) / sizeof(%s[0])) - 1;
        while (lo <= hi)
        {
            int mid = (lo + hi) / 2;
            int cmp = strcmp(s, %s[mid].en);
            if (cmp == 0)
                return %s[mid].zh;
            if (cmp < 0)
                hi = mid - 1;
            else
                lo = mid + 1;
        }
    }
    return s;
}''' % (name, table, table, table, table)

HELP_FILE = '/sdcard/Download/DSH-Go/sil-src-tmp/help_screen.c.txt'

def help_exclude():
    out = {'(press any key)', '^l', 'switch language', 'Arrow keys', 'Enter'}
    if os.path.exists(HELP_FILE):
        for b in ex.extract_literals(open(HELP_FILE, encoding='latin-1').read()):
            try:
                out.add(b.decode('ascii'))
            except UnicodeDecodeError:
                pass
    return out

def main():
    cache = load_json(CACHE, {})
    seg_cache = load_json(SEG_CACHE, {})
    # 清理旧缓存中的重复短语，并强制重新组装完整条目
    seg_cache = {k: collapse_repeats(v) for k, v in seg_cache.items()}
    json.dump(seg_cache, open(SEG_CACHE, 'w'), ensure_ascii=False)
    cache = {}
    msg, ui = extract_sets()
    ui = sorted(set(ui) | EXTRA_UI)
    # 过滤明显非文本
    def ok(s):
        if '//' in s and 'http' not in s:
            return False
        if s.strip().startswith('+---') or s.strip().startswith('---'):
            return False
        if len(s) > 15 and sum(c.isalpha() for c in s) / len(s) < 0.3:
            return False
        return True
    def ok_msg(s):
        if s.startswith(' '):
            return False
        t = s.strip()
        if len(t) < 3:
            return False
        if ' ' not in t and not any(ch in t for ch in '.!?:;,'):
            return False
        return True
    def ok_ui(s):
        if s.strip().startswith('+---') or s.strip().startswith('---'):
            return False
        if len(s) > 15 and sum(c.isalpha() for c in s) / len(s) < 0.3:
            return False
        if re.fullmatch(r'\^?[A-Za-z]', s.strip()):
            return False
        return True
    msg = [s for s in msg if ok(s) and ok_msg(s)]
    ui = [s for s in ui if ok(s) and ok_ui(s)]
    hx = help_exclude()
    ui = [s for s in ui if s not in hx and s not in NO_TRANSLATE]
    print('msg', len(msg), 'ui', len(ui), flush=True)
    allc = sorted(set(msg) | set(ui))
    T = h1.Translator(seg_cache)
    translate_all(allc, cache, seg_cache, T)

    msg_entries = sorted((s, cache.get(s, s)) for s in msg if cache.get(s, s) != s)
    ui_entries = sorted((s, cache.get(s, s)) for s in ui if cache.get(s, s) != s)
    desc_entries = sorted((s, DESC_OVERRIDES[s]) for s in DESC_OVERRIDES)
    print('translated msg entries', len(msg_entries), 'ui entries', len(ui_entries), flush=True)
    print('desc entries', len(desc_entries), flush=True)

    out = []
    out.append('/* File: ui_zh.c - 运行时界面翻译表（自动生成） */')
    out.append('#include "angband.h"')
    out.append('')
    out.append('typedef struct { const char* en; const char* zh; } ui_zh_entry;')
    out.append('')
    out.append(write_table('ui_msg_table', msg_entries))
    out.append('')
    out.append(write_table('ui_ui_table', ui_entries))
    out.append('')
    out.append(lookup_fn('ui_translate_msg', 'ui_msg_table'))
    out.append('')
    out.append(lookup_fn('ui_translate_ui', 'ui_ui_table'))
    out.append('')
    out.append(write_table('ui_desc_table', desc_entries))
    out.append('')
    out.append(lookup_fn('ui_translate_desc', 'ui_desc_table'))
    out.append('')
    open(OUT_C, 'w').write('\n'.join(out))
    print('wrote', OUT_C, flush=True)

if __name__ == '__main__':
    main()
