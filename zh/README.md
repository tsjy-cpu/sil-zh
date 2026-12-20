# Sil-Q 汉化版（sil-zh）

本仓库是 **Sil-Q 1.5.1-beta1** 的中文汉化分支，基于上游
[sil-quirk/sil-q](https://github.com/sil-quirk/sil-q) 的 commit
`4e417a7`（2026-05-12）。

原版 `~/sil` 不动，汉化版运行在 `~/sil-zh`，英文原版运行在 `~/sil-en`；
两者共享存档，可以通过启动器或游戏内 `Ctrl-L` 切换。

## 目录结构

```text
src/                    打过补丁的 Sil-Q 源码
lib/                    上游原版数据（英文 edit、xtra、pref 等）
zh/
  data/lib/edit/        汉化后的 13 个 lib/edit/*.txt（GBK）
  scripts/              数据/界面翻译与补丁脚本、翻译缓存
  docs/                 汉化报告、协作进度、测试记录
  launchers/            silq / sil-zh / sil-en 启动器
  tests/                pty 回归测试脚本
  install.sh            构建并安装到 ~/sil-zh
  commit.sh             提交并推送当前改动
```

## 主要改动

- **终端中文渲染**：`src/main-gcu.c` 用 iconv 将 GBK 转为 UTF-8 后交给
  ncursesw；`src/z-term.c` 对含高位字节的行强制整行重绘，避免 GBK 双字节被
  局部刷新拆开；`src/util.c` 的读行/换行放行 `>=0x80` 字节。
- **数据汉化**：`lib/edit/*.txt` 机翻 + 人工术语表（`zh/scripts/sil_terms.py`），
  生成 `zh/data/lib/edit/`（GBK）。
- **运行时界面翻译层**：`src/ui_zh.c`（由 `zh/scripts/build_ui_zh.py` 生成），
  包含消息表与静态界面表；`src/util.c`、`src/z-term.c` 接入
  `ui_translate_msg()` / `ui_translate_ui()`。
- **设置界面**：`src/cmd4.c` 的 `do_cmd_options_aux()` 对选项说明、是/否、
  延迟/生命阈值等格式化行调用 `ui_translate_ui()`；界面/视觉/挑战/调试四个
  子页均已汉化。
- **角色创建**：`src/birth.c` 中文说明（独立中文行，避免高亮叠字）。
- **帮助界面**：`src/files.c` 中英文三页帮助，`?` 打开，界面内 `Ctrl-L` 即时
  切换帮助语言。
- **中英文切换**：`silq zh` / `silq en`；正常游戏中 `Ctrl-L` 先存档，再由
  启动器自动换语言并 `-u<角色名>` 读档重开；教程模式不保存，因此不切换。
- **物品名规则**：`src/object1.c` 中文模式去掉英文冠词/复数、` of ` 改为
  间隔号；英文模式恢复原版规则。

## 构建与安装

依赖：CMake、gcc、ncursesw/ncurses、iconv（Termux 下已具备）。

```sh
cd <repo>
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j"$(nproc)"
./zh/install.sh              # 默认安装到 ~/sil-zh
# 或指定目录
./zh/install.sh "$HOME/sil-zh"
```

安装脚本会：

1. 把上游 `lib/` 复制到目标目录；
2. 复制 `build/sil`；
3. 用 `zh/data/lib/edit/` 覆盖 `lib/edit`；
4. 删除 `lib/data/*.raw`，让游戏从中文 edit 重新生成缓存。

英文原版目录 `~/sil-en` 可由原版 `~/sil` 复制后替换为同一个 `sil` 二进制，
并把 `~/sil-en/lib/save` 软链接到 `~/sil-zh/lib/save`。

## 启动与切换

```sh
silq zh        # 中文版
silq en        # 英文原版
silq toggle    # 切换默认语言并启动
silq status    # 查看默认语言
sil-zh         # 等同于 silq zh
sil-en         # 等同于 silq en
```

游戏内：

- 正常游戏：`Ctrl-L` 存档 → 退出 → 启动器换语言并读档重开。
- `?` 帮助界面：`Ctrl-L` 即时切换中英文帮助（不重启）。
- 教程：`Ctrl-L` 只提示，不执行切换（教程不保存进度）。

## 重新生成翻译

脚本中的路径是原开发环境（Termux `~/silq-src`、Ubuntu
`/root/test/tome2-zh`、共享目录 `/sdcard/Download/DSH-Go`）的路径，
换环境时请先按需修改脚本顶部的 `BASE`、`SIL_SRC`、`SIL_OUT` 等变量。

数据翻译：

```sh
python3 zh/scripts/translate_sil.py
# 生成 zh/data/lib/edit（GBK），复制到安装目录后删除 lib/data/*.raw
```

界面翻译表：

```sh
python3 zh/scripts/build_ui_zh.py
# 生成 ui_zh.c，复制到 src/ui_zh.c 后重新编译
```

离线翻译模型不在仓库中，原环境路径为
`/root/test/tome2-zh/models/en_zh`（Argos en→zh + CTranslate2）。如果缓存
`sil_cache.json` / `sil_ui_cache.json` 已覆盖全部条目，可直接复用缓存。

## 不翻译的内容

- `names.txt`：随机人名生成器，保留英文。
- `vault.txt` 的 `D:` 行：ASCII 地图，保留原样；只翻译 `N:` 名称。
- 角色信息界面底部提示行：
  `notes   change name   save to a file   abilities   increase skills   ESC`
  按用户要求保留英文原版，在 `build_ui_zh.py` 的 `NO_TRANSLATE` 中排除。
- `?` 帮助的英文原文：从 UI 表排除，保证帮助界面中英文切换有效。
- `text_out_c()` 暂未接入翻译表：该路径会收到 `" a"`、`" and "` 之类
  描述片段，直接翻译会破坏物品/怪物描述拼接。

## 提交记录

以后对 sil-zh 的改动都请提交到本仓库：

```sh
cd <repo>
git status
git add -A
git commit -m "sil-zh: 说明本次改动"
git push origin sil-zh
```

或使用辅助脚本：

```sh
./zh/commit.sh "sil-zh: 说明本次改动"
```

## 许可

上游 Sil-Q 采用 GPL-2.0 或 Angband 许可证二选一；本仓库的汉化修改沿用同样
许可。原始版权与许可见 `LICENSE.md`。
