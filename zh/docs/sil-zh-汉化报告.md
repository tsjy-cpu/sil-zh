# Sil-Q 汉化报告

- 日期：2026-12-20
- 对象：Sil-Q 1.5.1-beta1（Termux / Android，aarch64）
- 上游仓库：<https://github.com/sil-quirk/sil-q>
- 本地源码：`~/silq-src`（commit `4e417a7`，2026-05-12，1.5.1-beta1）
- 中文版目录：`~/sil-zh`
- 英文原版目录：`~/sil-en`（与中文版共享存档）
- 启动命令：`silq`（默认中文）、`silq zh`、`silq en`
- 原版 `~/sil` 未改动

## 1. 本次任务

在已经完成数据文件汉化的基础上，把 Sil-Q 的**游戏内帮助界面**（按 `?` 打开的 3 页帮助）也汉化。

完成情况：

- `src/files.c` 中的 `show_help_screen()` 三页帮助文本全部替换为中文
- 帮助页脚提示 `(press any key)` 改为 `（按任意键）`
- 重新编译并部署到 `~/sil-zh/sil`
- 通过伪终端自动化测试：从主菜单进入教程，按 `?` 打开帮助，空格翻完 3 页并退出，中文显示正常
- 追加：中英文切换功能（`silq zh` / `silq en`，游戏内 `Ctrl-L`），详见第 9 节

## 2. 帮助界面汉化详情

帮助界面由 `do_cmd_help()`（`src/files.c`）调用，入口是游戏中的 `?` 键（`src/dungeon.c`）。界面为 80×24 字符、三页：

| 页 | 原内容 | 汉化后 |
|---|---|---|
| 1 | Movement etc / Miscellaneous | 移动等 / 杂项：数字键盘图、方向键、Shift/Ctrl 互动、等待/休息、射击、歌唱、潜行、重复命令、查看、地图、主菜单、能力界面、角色卡、选项、保存、保存退出、放弃游戏 |
| 2 | Terrain / Items / Item Commands | 地形 / 物品 / 物品命令：墙、石英矿脉、碎石、门、守卫之门、楼梯、熔炉、陷阱、守卫符文、空地；剑、斧与长柄武器、钝器、软甲、锁甲、盾牌、其他护甲、戒指、护身符、光源、弓、箭、食物、药水、法杖、乐器、油瓶；使用、丢弃、查看、投掷、投掷（自动瞄准）、销毁、题字 |
| 3 | Superfluous / Advanced / hjkl movement | 其他 / 高级 / hjkl 移动：背包、已装备物品、拾取、穿戴/持握、卸下、吃食物、喝药水、激活法杖、演奏乐器、打开门/箱子、关门、撞门、解除陷阱、挖掘、下楼、上楼、打造物品；写笔记、保存屏幕截图、设置宏、设置颜色、显示之前的信息、重绘屏幕、切换窗口中的背包/装备显示、版本信息；hjkl 键位图与说明 |

实现要点：

- 帮助文本**不是外部文件**，而是硬编码在 `src/files.c` 的 `show_help_screen()` 中；1.5.1-beta1 没有 `lib/xtra/help` 目录，因此只能改源码并重新编译。
- 保持原来的三栏布局：左列 `col=3`，中列 `col=27`，右列 `col=52`（第 3 页高级区 `col=34`，hjkl 区 `col=35`）。
- 中文在终端占 2 列，翻译时按 80 列重新核算了列位置；原文中把关键词拆开单独上色的写法合并为整句中文（中文语序不同），按键名与 `angband_keyset` 条件分支保留。
- 源文件仍保持纯 ASCII：中文按 GBK 编码后用 C 八进制转义写入字符串字面量；运行时由已打补丁的 GCU 渲染层做 GBK→UTF-8 转换后显示。
- 共替换约 **105 条**帮助文本字符串（3 页合计）。

## 3. 此前完成的数据汉化（随本报告一并交付）

`lib/edit/*.txt` 已整体机翻为中文 GBK 并安装：

| 文件 | N 行（名称） | D 行（描述） | 说明 |
|---|---:|---:|---|
| ability.txt | 84 | 156 | 天赋名称与说明 |
| artefact.txt | 122 | 272 | 神器名称与描述 |
| flavor.txt | 108 | 108 | 戒指/宝石等材质名 |
| history.txt | 95 | 95 | 角色背景（N 为数值索引，不翻译） |
| house.txt | 11 | 42 | 家族名称与描述 |
| monster.txt | 153 | 342 | 怪物名称与描述 |
| object.txt | 196 | 347 | 物品名称与描述（含教程 Notes） |
| race.txt | 4 | 22 | 种族名称与描述 |
| special.txt | 73 | 0 | 特殊词缀（如 of Protection） |
| terrain.txt | 84 | 0 | 地形名称 |
| vault.txt | 160 | 1736 | 只翻译 N 名称；D 是 ASCII 地图，不翻译 |
| names.txt | 601 | 0 | 随机人名生成器，保留英文 |
| limits.txt | 0 | 0 | 仅数值限制，不翻译 |

- 去重后实际机翻约 **1347 条**文本（缓存：`/root/test/tome2-zh/sil_cache.json`）。
- 关键术语做了 46 条人工校正：力量、灵巧、击退、长柄武器精通、冲锋、四大种族（诺多族/辛达族/瑙格族/伊甸人）、各大家族名、特殊词缀前缀等。
- 物品名保留 `&`、`~` 标记；`object1.c` 中去掉英文冠词 `a/an/The` 与复数 `s`，` of ` 改为中文间隔号 `·`。
- 删除 `lib/data/*.raw` 后由游戏根据新的 `edit/*.txt` 重新生成 raw 缓存。

## 4. 源码改动清单

`git diff --stat`（`~/silq-src`）：

- `src/files.c`：保留中文帮助 `show_help_screen_zh()`，加入英文原版帮助 `show_help_screen_en()`，由 `sil_use_chinese` 选择；新增 `do_cmd_switch_language()`；帮助页脚按语言显示
- `src/ui_zh.c`：运行时翻译表（自动生成）：875 条消息 + 501 条静态界面文本
- `src/util.c`：`msg_print_aux()` 与 `msg_format()` 接入 `ui_translate_msg()`
- `src/z-term.c`：`Term_addstr()` 接入 `ui_translate_ui()`（主菜单、HUD、角色信息等）
- `src/birth.c`：角色创建界面中文说明（独立中文行，避免高亮叠字）
- `src/cmd4.c`：设置页面 `do_cmd_options_aux()` 对 `option_desc`、yes/no、延迟/生命阈值等格式化行调用 `ui_translate_ui()`
- `src/main-gcu.c`：`Term_text_gcu()` 中用 iconv 把 GBK 转为 UTF-8 再交给 ncursesw 渲染；`init_gcu()` 中设置 locale
- `src/z-term.c`：含高位字节的行强制整行重绘，避免局部刷新把 GBK 双字节拆开导致 `?` 乱码
- `src/util.c`：`my_fgets()` 与文本输出换行函数放行 `>=0x80` 字节
- `src/object1.c`：中文模式去掉英文冠词/复数后缀、` of ` 改为间隔号；英文模式恢复原版规则
- `src/variable.c`、`src/externs.h`、`src/main.c`：全局 `sil_use_chinese`，由环境变量 `SIL_LANG` 决定
- `src/dungeon.c`：新增 `Ctrl-L` 调用语言切换命令
- `CMakeLists.txt`：加入 `src/ui_zh.c`，链接 `iconv`
- `src/config.h`、`src/h-system.h`：Android/Termux 构建兼容（跳过 setuid/setgid 逻辑、条件包含 `sys/timeb.h`）

完整补丁：`/sdcard/Download/DSH-Go/sil-zh-patches.diff`

构建与部署：

```sh
cd ~/silq-src
cmake --build build -j"$(nproc)"
cp build/sil ~/sil-zh/sil
cp build/sil ~/sil-en/sil
```

当前二进制：`~/sil-zh/sil` 与 `~/sil-en/sil` 相同（1,177,552 字节，MD5 `741c17a184dd6c5d5e5c1c9975738941`）。`~/sil-en` 与 `~/sil-zh` 共享存档目录（`~/sil-en/lib/save` 指向 `~/sil-zh/lib/save`）。

## 5. 验证

测试方式：用 Python `pty` 在 Termux 中启动 `~/sil-zh/sil`，抓取终端输出并剥离转义序列。

流程：

1. 启动游戏，主菜单选 `a) Tutorial`，进入教程
2. 按任意键关闭教程说明
3. 按 `?` 打开帮助
4. 按空格依次翻到第 2、3 页
5. 再按空格退出帮助，回到游戏

结果：

- 三页帮助全部显示中文，无 `?` 乱码，布局未明显错位
- 翻页、退出正常，退出后回到游戏画面
- 抽样文字：
  - 第 1 页：`移动等`、`杂项`、`使用数字键或方向键`、`按住 Ctrl 或按 / 与方格互动：`、`从箭袋 1/2 射击`
  - 第 2 页：`地形`、`物品`、`物品命令`、`石英矿脉`、`守卫之门`、`投掷（自动瞄准）`
  - 第 3 页：`其他`、`高级`、`hjkl 移动`、`切换窗口中的背包/装备显示`、`按 Shift 奔跑`
- 页脚提示：`（按任意键）`

测试记录：`/sdcard/Download/DSH-Go/sil-help-test.txt`
测试脚本：`~/ttytest_help.py`、`~/ttytest_help_save.py`

**中英文切换验证（追加）：**

- `silq zh` 启动：帮助三页为中文；`silq en` 启动：帮助三页为英文。
- 同一存档 `-uU0_a653`：中文模式背包显示“短剑 / 木头火炬”，英文模式显示 “a Shortsword / Wooden Torches”，确认英文模式加载的是原版数据。
- 正常游戏中按 `Ctrl-L`：自动存档并重启，中文→英文→中文双向切换成功，角色与背包状态保持。
- 帮助界面内按 `Ctrl-L`：中文帮助→英文帮助→中文帮助即时切换，不存档、不重启。
- 教程中按 `Ctrl-L`：提示“教程模式不保存进度，请先退出教程再切换语言。”，不会丢进度。

## 6. 已知限制与未完成项

- 机器翻译质量有限：部分能力名、怪物/物品描述生硬或词不达意（例如 `Power`→力量已校正，但仍有个别术语不准确）。
- 中文模式下，`?` 帮助、主菜单、角色创建、HUD、选项设置界面（界面/视觉/挑战/调试）均已汉化；仍有部分界面提示和独立屏幕未处理。需要对照原文时可用 `silq en` 或游戏内 `Ctrl-L` 切到英文原版。
- 游戏内 `Ctrl-L` 会先存档再重启；教程模式不保存进度，因此教程中不执行切换（会给出提示）。正常游戏可双向切换。
- `names.txt`（随机人名生成器）保留英文；`vault.txt` 只翻译名称，地图数据不翻译。
- 帮助页中的按键字母、hjkl 图示、数字键盘图保留 ASCII。
- 存档目录独立：汉化版存档在 `~/sil-zh/lib/save`，原版存档在 `~/sil/lib/save`。如需继续旧存档，需要把存档文件复制到 `~/sil-zh/lib/save`（同版本 1.5.1-beta1 兼容）。
- 中文显示依赖终端使用 UTF-8 编码并安装 CJK 等宽字体；Termux 下已验证正常。换用不支持中文的终端可能出现方块/乱码。
- 帮助界面硬编码在源码里，修改后必须重新编译；无法只替换数据文件生效。

## 7. 文件清单

| 路径 | 说明 |
|---|---|
| `~/sil-zh/` | 中文版（双语二进制 + 汉化后的 `lib/edit`） |
| `~/sil-en/` | 英文原版数据（双语二进制 + 原版 `lib/edit`，与中文版共享 `lib/save`） |
| `$PREFIX/bin/silq` | 中英文切换启动器 |
| `$PREFIX/bin/sil-zh` | 中文版启动包装（调用 `silq zh`） |
| `$PREFIX/bin/sil-en` | 英文版启动包装（调用 `silq en`） |
| `~/silq-src/` | 打过补丁的源码树 |
| `/sdcard/Download/DSH-Go/sil-zh-patches.diff` | 完整源码补丁 |
| `/sdcard/Download/DSH-Go/sil-orig/` | 原版 `~/sil` 的备份（5.1 MB） |
| `/sdcard/Download/DSH-Go/sil-src-tmp/` | 打补丁用的源码副本 |
| `/root/test/tome2-zh/translate_sil.py` | 数据文件翻译脚本 |
| `/root/test/tome2-zh/patch_help.py` | 帮助界面补丁生成脚本 |
| `/root/test/tome2-zh/patch_bilingual.py` | 中英文切换补丁生成脚本 |
| `/root/test/tome2-zh/build_ui_zh.py` | 运行时界面翻译表生成脚本 |
| `~/silq-src/src/ui_zh.c` | 运行时翻译表（875 消息 + 501 界面） |
| `/root/test/tome2-zh/sil_cache.json` | 数据翻译缓存（1347 条） |
| `/root/test/tome2-zh/sil_ui_cache.json` | 界面/消息翻译缓存 |
| `/root/test/tome2-zh/sil_ui_seg_cache.json` | 界面分句翻译缓存 |
| `/sdcard/Download/DSH-Go/sil-zh-协作进度.md` | 给 opencode 的协作进度与分工 |
| `/sdcard/Download/DSH-Go/sil-help-test.txt` | 帮助界面测试记录 |
| `~/ttytest_lang.py`、`~/ttytest_switch2.py`、`~/ttytest_inv.py` | 中英文切换测试脚本 |
| `/sdcard/Download/DSH-Go/sil-zh-汉化报告.md` | 本报告 |

## 8. 运行与回滚

运行汉化版（默认中文）：

```sh
silq
```

切换语言：

```sh
silq zh      # 中文版
silq en      # 英文原版
silq toggle  # 切换默认语言并启动
silq status  # 查看当前默认语言
```

游戏中按 `Ctrl-L` 切换整个游戏语言（先存档，再自动读档重启）；教程中不执行切换。
帮助界面内按 `Ctrl-L` 即时切换帮助页中英文（不重启）。

或直接运行：

```sh
sil-zh       # 中文
sil-en       # 英文原版
```

回滚到原版（原版 `~/sil` 未改动）：

```sh
cd ~/sil && ./sil
# 或
silg
```

本次未执行 `git commit` / `git push`（按要求保留本地工作区改动）。

## 9. 中英文切换功能（追加，2026-12-20）

### 使用方式

- 启动时选择：`silq zh`（中文）、`silq en`（英文原版）。
- 游戏内切换：正常游戏中按 `Ctrl-L`，游戏会先存档，然后退出；启动器自动切换到另一种语言，并用 `-u<角色名>` 读回同一存档。
- 帮助界面内切换：在 `?` 帮助页按 `Ctrl-L`，即时在中英文帮助之间切换，不存档、不重启，适合逐条对照。
- 教程模式不保存进度，教程中按 `Ctrl-L` 会提示先退出教程，不会丢失进度。
- 中文版和英文原版共用存档目录（`~/sil-en/lib/save` 软链接到 `~/sil-zh/lib/save`），因此同一个角色可以在两种语言之间继续。

### 实现方式

- 同一个二进制包含两套帮助界面：
  - `show_help_screen_zh()`：中文 3 页
  - `show_help_screen_en()`：原版英文 3 页
  - `show_help_screen(int i, bool english)` 根据参数选择；`do_cmd_help()` 用局部 `english` 变量，按 `Ctrl-L` 时翻转并重绘当前页
- `sil_use_chinese` 由环境变量 `SIL_LANG` 决定：`en`/`E` 开头为英文，否则中文。
- `object1.c` 的英文冠词 `a/an/The`、复数 `s` 和 ` of ` 连接词在英文模式下恢复原版行为，中文模式保持汉化行为。
- 游戏内 `Ctrl-L` 调用 `do_cmd_switch_language()`：
  1. 检查 `p_ptr->game_type`，教程模式只提示不切换
  2. 调用 `do_cmd_save_game()` 存档
  3. 在 `$HOME/.sil_lang_switch` 写入当前角色 `base_name`
  4. `quit(NULL)` 退出
- `silq` 启动器循环检测该标记：有标记就切换语言、读取角色名并重新启动；无标记正常退出。
- `silq` 会把当前语言记录在 `~/.silq_lang`，下次不带参数启动时沿用。

### 测试结果

- `silq zh`：帮助三页中文，背包物品为中文。
- `silq en`：帮助三页英文，背包物品为英文原版（例如 `a Shortsword`、`Wooden Torches`）。
- 正常游戏内 `Ctrl-L`：中文→英文→中文双向切换，存档和角色状态保持。
- 帮助界面内 `Ctrl-L`：中文帮助→英文帮助→中文帮助即时切换，不重启。
- 教程内 `Ctrl-L`：提示不保存进度，不退出。

## 10. 运行时界面翻译层（追加，2026-12-20）

在保持英文原版可切换的前提下，新增了运行时 UI 翻译机制，覆盖大量硬编码界面与消息。

### 覆盖内容

- **消息**：`msg_print()`、`msg_format()` 的动态消息，约 875 条（含 `%s`、`%d`、`%^s` 等占位符）。
- **静态界面**：`Term_putstr()` / `Term_addstr()` / `c_put_str()` / `put_str()` / `prt()` 的文本，约 551 条。
  - 主菜单：`a) 教程`、`b) 新角色`、`c) 读取存档`、`d) 退出`
  - 角色创建：`角色创建：`、方向键/回车说明、随机选项、游戏选项
  - HUD：力量/敏捷/体质/优雅、经验、生命、嗓音
  - 角色信息：姓名、种族、家族、属性、技能、装备
  - **设置界面**：设置主菜单、界面选项、视觉选项、挑战选项、调试选项、43 条选项说明、`是/否`、延迟/生命阈值、挑战提示、`Pref` 文件提示
  - 初始化/加载提示
  - **例外**：角色信息界面底部提示行 `notes   change name   save to a file   abilities   increase skills   ESC` 按用户要求保留英文原版，不进入翻译表（`build_ui_zh.py` 的 `NO_TRANSLATE`）
- 家族别名/短名：`house.txt` 的 `A:`/`B:` 字段（如 `Feanor` → `费诺`）已翻译。
- 英文模式（`silq en`）保持英文原版；中文模式才应用翻译表。

### 实现方式

- 新增 `src/ui_zh.c`（由 `/root/test/tome2-zh/build_ui_zh.py` 自动生成）：
  - `ui_msg_table`：消息翻译表（875 条）
  - `ui_ui_table`：静态界面翻译表（551 条）
  - `ui_translate_msg()` / `ui_translate_ui()`：精确匹配、二分查找
- `src/util.c`：
  - `msg_print_aux()` 对 `msg_print` 文本做翻译
  - `msg_format()` 在格式化前翻译格式字符串，保留占位符顺序
- `src/z-term.c`：
  - `Term_addstr()` 对静态界面文本做翻译
  - 英文帮助页已从 UI 表中排除，帮助界面的 `Ctrl-L` 中英文即时切换仍然有效
- 未接入 `text_out_c()`：该路径常收到 `" a"`、`" and "` 这类描述片段，直接翻译会破坏物品/怪物描述拼接；数据文件中的描述已经汉化。

### 验证

- `silq zh` 主菜单、角色创建、HUD、角色信息、设置界面（界面/视觉/挑战）均显示中文。
- 设置页实测：`界面选项`、`视觉选项`、`挑战选项` 的选项说明、`是/否`、页脚提示均为中文，列对齐正常。
- `silq zh` 吃食物触发消息显示中文（如“它充满了新的活力和精神 你满了!”）。
- 帮助界面：中文帮助按 `Ctrl-L` 切英文，不被 UI 表再次翻回中文。
- `silq en` 主菜单与帮助保持英文原版。
- `?` 帮助三页中文/英文切换正常；游戏内 `Ctrl-L` 语言切换仍可用。

### 仍待完成

- `text_out()` / `text_out_c()` 路径中的静态文本（需要过滤片段后单独建表）。
- 通过变量、`format()`、辅助函数拼接而未被提取的界面文本。
- D 行描述段落仍是机翻（例如“装甲/伪造/卷”等词），需要进一步润色。opencode 已完成装备/神器/怪物/材质名称术语校正（`sil_terms.py`，829 条覆盖 + 12 条完整复合名），并已安装验证；示例：`Dagger`→匕首、`Cloak`→斗篷、`Spear`→长矛、`Shovel`→铲子、`Crown`→王冠、`Helm`→头盔、`Lembas`→兰巴斯、`Wooden Torch`→木火把。
- 死亡/高分榜/知识界面、宏/颜色、挤压菜单等独立屏幕的布局与翻译 QA。
- `names.txt` 随机人名、`vault.txt` 地图保持原样。

关键文件：

- `/root/test/tome2-zh/build_ui_zh.py`：UI 翻译表生成脚本
- `/root/test/tome2-zh/sil_ui_cache.json`：完整消息/界面翻译缓存
- `/root/test/tome2-zh/sil_ui_seg_cache.json`：分句翻译缓存
- `/sdcard/Download/DSH-Go/sil-src-tmp/ui_zh.c`：生成的 C 表
- `~/silq-src/src/ui_zh.c`：已编译进二进制
