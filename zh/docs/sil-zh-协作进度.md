# Sil-Q 汉化协作进度（给 opencode）

- 更新时间：2026-12-20
- 工作目录：Termux `~/silq-src`；Ubuntu 共享副本 `/sdcard/Download/DSH-Go/sil-src-tmp/`
- 当前二进制：`~/sil-zh/sil` 与 `~/sil-en/sil`，MD5 `c510ff322d725d4cd5af6d834128e609`
- 启动器：`silq`（`silq zh` 中文、`silq en` 英文原版、`silq toggle`、`silq status`）
- 原版 `~/sil` 未改动

## 已经完成

1. 数据文件机翻：13 个 `lib/edit/*.txt`，约 1347 条名称/描述，中文 GBK。
2. 帮助界面：`?` 帮助三页中英文双语，帮助界面内 `Ctrl-L` 即时切换。
3. 中英文切换：游戏内 `Ctrl-L` 存档后由 `silq` 启动器换语言并读档重开；中英文共享存档。
4. 运行时界面翻译层 `src/ui_zh.c`（自动生成）：
   - 消息表 `ui_msg_table`：875 条（`msg_print` / `msg_format`）
   - 静态界面表 `ui_ui_table`：501 条（`Term_addstr`）
   - 主菜单、角色创建、HUD、选项菜单、角色信息、加载提示已中文显示
5. 角色创建界面中文说明（`src/birth.c` 独立中文行，避免高亮叠字）。
6. English 模式（`silq en`）保持英文原版，不被中文翻译表影响。
7. **设置界面已汉化（2026-12-20）**：`选项` 主菜单、界面/视觉/挑战/调试四个子页、43 条 option_desc、是/否、延迟/生命阈值、挑战提示、Pref 文件提示；`cmd4.c` 的 `do_cmd_options_aux()` 已调用 `ui_translate_ui()`。

## 仍未完成 / 建议分工

### 建议由 opencode 接手

1. **数据术语校正（已完成，2026-12-20）**
   - 新增术语表 `sil_terms.py`（已复制一份到 `/sdcard/Download/DSH-Go/`）：
     - `SEG_OVERRIDES`：829 条（装备/神器/词缀/地形/天赋/怪物/宝库/材质颜色/属性）
     - `NAME_FULL`：12 条带 & / ~ 的完整复合名（`Pair of Boots`→一双靴子等）
   - `translate_sil.py` 已在加载缓存后强制 `cache.update(SEG_OVERRIDES)`，`tr_name_cached` 优先查 `NAME_FULL`；
     重新生成了 `/sdcard/Download/DSH-Go/sil-zh/lib/edit`（13 个 GBK 文件，N 行数量与原版一致）。
   - 已校正示例：Dagger→匕首、Cloak→斗篷、Spear→长矛、Shovel→铲子、Crown→王冠、Helm→头盔、
     Mail Corslet→锁甲胸衣、Great Helm→巨盔、Ring→戒指、Pair of Boots→一双靴子、Piece of Dark Bread→一块黑面包；
     神器/怪物名按《精灵宝钻》常见译名（Melian→美丽安、Morgoth→魔苟斯、Glaurung→格劳龙、Shelob→尸罗等）；
     词缀统一 `·` 前缀、括号词缀用中文括号；flavor 材质（Serpentine 蛇纹石、Jade 玉、Jet 黑玉…）全部修正。
   - **已安装验证（2026-12-20）**：新 `lib/edit` 已同步到 `~/sil-zh/lib/edit`，删除 `lib/data/*.raw` 后由游戏重建；`silq zh -uU0_a653` 可正常加载，背包显示“一块兰巴斯”“木火把”，角色信息显示“弓”等，未发现解析错误。旧版 edit 备份在 `~/sil-zh/lib/edit.bak-before-terms`。
   - **仍未做**：D 行描述段落仍是机翻（仍有“装甲/伪造/卷”等词），留待 QA / `text_out` 阶段一起处理。
2. **家族短名/别名（已完成）**
   - `lib/edit/house.txt` 的 `A:`、`B:` 字段已翻译（无家族/费诺/芬国昐/费纳芬等），`translate_sil.py` 已加入映射。
3. **其余屏幕 QA**
   - 死亡/墓碑、高分榜、知识界面、宏/颜色、挤压菜单、商店/熔炉等独立屏幕（设置界面已由 lead 完成）。
   - 检查是否有机械翻译导致的长文本溢出、错位、叠字。

### 建议由 lead（我）接手

1. **`text_out` / `text_out_c` 静态文本**
   - 该路径有大量片段（如 `" a"`、`" and "`），直接接翻译表会破坏物品/怪物描述。
   - 计划单独提取“完整句子/段落”（长度、标点、前后空白过滤）建 `ui_translate_desc()`，再接入 `text_out_c`。
2. **未提取到的辅助函数/格式化字符串**
   - 例如 `format()` 直接拼出的动态标签、`note()` 之外的辅助函数。
3. **最终布局与全流程回归测试**。

## 工具与文件

- 界面翻译表生成：
  ```sh
  python3 /root/test/tome2-zh/build_ui_zh.py
  ```
  生成 `/sdcard/Download/DSH-Go/sil-src-tmp/ui_zh.c`，再复制到 `~/silq-src/src/ui_zh.c`。
- 数据翻译：
  ```sh
  python3 /root/test/tome2-zh/translate_sil.py
  ```
  生成 `/sdcard/Download/DSH-Go/sil-zh/lib/edit`（GBK）。复制到 `~/sil-zh/lib/edit` 后删 `~/sil-zh/lib/data/*.raw`。
- 重新编译：
  ```sh
  cd ~/silq-src
  cmake --build build -j"$(nproc)"
  cp build/sil ~/sil-zh/sil
  cp build/sil ~/sil-en/sil
  ```
- 界面翻译缓存：
  - `/root/test/tome2-zh/sil_ui_cache.json`：完整条目
  - `/root/test/tome2-zh/sil_ui_seg_cache.json`：分句缓存
- 数据翻译缓存：
  - `/root/test/tome2-zh/sil_cache.json`
- 当前报告：
  - `/sdcard/Download/DSH-Go/sil-zh-汉化报告.md`
  - `~/sil-zh/汉化报告.md`

## 注意事项

- 不要直接改 `src/ui_zh.c`；改 `build_ui_zh.py` 的 `OVERRIDES` 或缓存后重新生成。
- `files.c` 的英文帮助文本已从 UI 表排除；新增 UI 表条目时不要把帮助页文本加回去，否则帮助界面的 `Ctrl-L` 中英文切换会失效。
- 不要在没有过滤的情况下把 `text_out_c` 接到 `ui_translate_ui`；会破坏 `" a"` 这类描述片段。
- 角色信息界面底部提示行 `notes   change name   save to a file   abilities   increase skills   ESC` 按用户要求保留英文原版（`build_ui_zh.py` 的 `NO_TRANSLATE`），不要重新加入翻译表。
- 测试英文模式：`silq en`，确认主菜单/帮助/消息仍为英文。
- 测试中文模式：`silq zh -uU0_a653`，按 `O` 选项、`@` 角色信息、`?` 帮助、`Ctrl-L` 切换。
