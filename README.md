# Blender Anime Skills

面向 Codex 的三渲二角色制作工具。可选独立的全流程技能，也可按部位安装原有的五项技能，两个下载包分别维护。

## 独立技能 · 从原画到可动角色

[`anime-turnaround-modeling`](anime-turnaround-modeling/SKILL.md) 将中性主设、全身与头部各自的三视角原画和转面参考用于角色制作。覆盖头部体积、立体发束、眼神与侧颜、衣物材质、绑骨蒙皮、表情和动作回读。附带可选的 Python 截面试样工具。

只发一张人设图时，技能会先问想生成哪些视图、是否有画风参考。可以先不生图，也可以只补指定视角。已说明的选择会直接沿用。

[下载独立技能 1.2.1](https://github.com/StalinLoveYouForever/Blender-Anime-Modeling/releases/download/anime-turnaround-modeling-v1.2.1/anime-turnaround-modeling-1.2.1.zip) · [版本说明与校验文件](https://github.com/StalinLoveYouForever/Blender-Anime-Modeling/releases/tag/anime-turnaround-modeling-v1.2.1)

解压后把完整的 `anime-turnaround-modeling` 目录放进用户主目录或项目根目录下的 `.agents/skills/`。已有同名版本时先在搜索路径外备份，保留本地修改。无需安装五项技能包。可用下列请求开始。

> 请用 `$anime-turnaround-modeling` 核对主设和四组参考，结合转面调整头模与发束，按交付需要完成蒙皮和表情动作复验。

## 五项技能包的下载和导入

当前技能版 **skills-v1.2.0**。在仓库的 **Releases** 中按标签选择技能版，下载 `Blender-Anime-Skills-1.2.0.zip` 可一次获得五份。只需单项时下载对应名称的 ZIP。附件的 SHA-256 见同版 `SHA256SUMS.txt`。仓库首页的 **Code → Download ZIP** 是主分支源码，可能有额外的外层目录。模型工程的发布包与技能分开维护。

1. 先在技能搜索路径以外解压，找到直接含 `SKILL.md` 的 `blender-anime-*` 目录。每份保留 `agents`、`references` 和 `scripts`。只选一个安装范围。
2. 跨项目使用时复制到用户主目录的 `.agents/skills/`。仅限当前项目时复制到项目根目录的 `.agents/skills/`。例如 `.agents/skills/blender-anime-hair/SKILL.md`。不要把整包外层复制进去，也别重复安装同名技能。
3. **升级**前先清点用户和项目目录里的同名旧版，留意以前装在 `.codex/skills/` 的副本。备份完整旧目录到技能搜索路径以外，单独保留本地改动。验证新目录后在原安装位置整目录替换，避免把过时脚本混进新版。需要回退时把本次新目录移出搜索路径，再还原备份。
4. 在目标项目中检查五份技能的 `metadata.version`，本版均为 `"1.2.0"`。在 Codex CLI 或 IDE 扩展使用 `/skills` 或输入 `$` 查找。若未识别，核对嵌套层级、名称冲突和启用状态，再重启 Codex。[技能安装与调用说明](https://learn.chatgpt.com/docs/build-skills)

也可以直接把压缩包交给本地 Codex，并说明需要的范围。

> 将这个技能包安装到用户级技能目录，保留脚本和参考资料。若有同名旧版，先比对并在搜索路径外备份，再用新版替换。检查版本、目录结构和实际可发现性，列出尚未验证的内容。

## 按需使用

五份技能都能单独使用。按当前问题选择相关技能和参考段落，已有信息足够时可直接处理。示例里的工具、参数和做法可按工程替换。

制作前，沿原设的真实边界描线，确定形状、遮挡和分件。新做或重做头部时，先调整头模，接回身体后核对比例与肤色。验收时先关掉辅助线看整体是否自然美观，再独立描出同机位实模的轮廓，叠图核对还原度，最后处理技术问题。修后回到成图复看。详见[独立描线与复验](blender-anime-model/references/review.md)。

## 从指定画风的人设图开始

1. **角色看概念，画法看指定参考。** 依用户概念和图片保留身份、体型、服装、挑染分布与颜色，按指定画风重绘二维主设。若用户指定现成主稿则沿用，没有指定新画风时尊重当前设计。
2. **第一张就校准眼睛。** 先重置表情，按用户指定参考核对双眼大小与开度，保持自然睁眼平视。原来的半睁、眯眼和微笑各留预设，避免进入基础网格或默认姿势。
3. **定稿后再派生。** 核对主稿并标识现行版号。用生效的重绘稿作为建模、修复和验收原画。按同一画风补齐正侧背、必要角度及分件，标出推断，旧画法和未采用稿不能混入。详见[主稿选用与重绘](blender-anime-model/references/design.md)和[出图与对齐工作表](blender-anime-model/references/views.md)。
4. **同机位、同尺度核对实模。** 比较正侧背、斜侧、极端仰视与俯视。分开核对头颅体积、发际和眼部遮挡，既看问题特写也看邻区。修后复验原场景、其他角度和动作，检查工程重开与导出回放。生成图只作设计参考。

需要独立审查时，按[审查与制作交接表](blender-anime-model/references/review.md)约定工程单写入，复用同批实模证据。

## 五类技能与调用示例

| 技能 | 可以直接发给 Codex 的请求 |
| --- | --- |
| [生图、拆分、制作建模](blender-anime-model/SKILL.md) | `$blender-anime-model` 依指定画风和眼部参考重绘中性主设，核对版本后补齐多角度与拆件，以现行稿建模并同机位复验。 |
| [手部制作与优化](blender-anime-hands/SKILL.md) | `$blender-anime-hands` 用现行分件稿对齐掌背与掌心，按原机位和侧面复测拇指对掌、转腕与袖口的过渡。 |
| [头发制作与优化](blender-anime-hair/SKILL.md) | `$blender-anime-hair` 按现行重绘稿核对挑染位置与固有色，对照头颅、发际和眼部，复查侧后、极端仰视、俯视与转头。 |
| [动作调整与肢体优化](blender-anime-motion/SKILL.md) | `$blender-anime-motion` 按现行设定复测关节和衣物接触，在原机位和侧后回放动作，检查清空表情后的初始姿势。 |
| [面部调整与表情优化](blender-anime-face/SKILL.md) | `$blender-anime-face` 按指定眼部参考校准双眼大小和开度，核对各视角与灰模，把眯眼笑单列预设并检查回零。 |

## 配套工具

工具只依赖 Python 3.9 及以上版本的标准库。输入格式和输出说明见各技能的 `references/` 目录。

| 工具 | 用途 |
| --- | --- |
| [reference_audit.py](blender-anime-model/scripts/reference_audit.py) | 用 `--example-design` 核对主稿、眼部记录、错版、缺角与实模误用 |
| [loft.py](blender-anime-model/scripts/loft.py) | 从有序截面建立体块并可选写出 OBJ |
| [fit_palm.py](blender-anime-hands/scripts/fit_palm.py) | 同侧手的局部基底、拇指根投影、掌长与尺度拟合 |
| [hair_guide.py](blender-anime-hair/scripts/hair_guide.py) | 发束中心线前后次序、间隙、折角与可选截面转向 |
| [hair_islands.py](blender-anime-hair/scripts/hair_islands.py) | 在 JSON 或打开的 Blender 工程里定位彼此分离的面片，按包围盒复核遮挡 |
| [spring_chain.py](blender-anime-hair/scripts/spring_chain.py) | 固定发根，测回摆、段长和碰撞净距 |
| [pose_audit.py](blender-anime-motion/scripts/pose_audit.py) | 检查已采样的接触窗口、滑移、穿入与悬空 |
| [cloth_proxy.py](blender-anime-motion/scripts/cloth_proxy.py) | 试算代理布片与胶囊碰撞，筛查异常折回 |
| [expression_mix.py](blender-anime-face/scripts/expression_mix.py) | 将预设、视线和口型输入转换为形态键权重 |
| [seam_check.py](blender-anime-face/scripts/seam_check.py) | 对比成对边界点的位置、颜色、法线和描边 |

## 使用范围

- 请自备原创或已获授权的设计和模型。生成参考图需要绘图工具，编辑、渲染和回读角色需要 Blender 或目标播放器。
- 手部篇的匿名实测尺寸仅供比例分析参考。更换角色时请重新测量。
- 局部修形、预计算模拟和实时物理需分别验收。交付前请核查固定机位、多视图、过渡帧和目标格式的回读结果。
