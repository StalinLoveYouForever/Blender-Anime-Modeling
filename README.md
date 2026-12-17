# Blender Anime Skills

五份面向 Codex 的三渲二角色制作技能。可以从设定图开始建模，也可以单独调整已有角色的比例、骨架、衣料、发片或表情。每份技能都包含操作流程、技术参考和可离线运行的 Python 工具。

## 下载和导入

首个独立技能版 **skills-v1.0.0**。在仓库的 **Releases** 中按标签选择技能版，下载 `Blender-Anime-Skills-1.0.0.zip` 可一次获得五份。只需单项时下载对应名称的 ZIP。附件的 SHA-256 见同版 `SHA256SUMS.txt`。仓库首页的 **Code → Download ZIP** 是主分支源码，可能有额外的外层目录。模型工程的发布包与技能分开维护。

1. 先在技能搜索路径以外解压，找到直接含 `SKILL.md` 的 `blender-anime-*` 目录。每份保留 `agents`、`references` 和 `scripts`。只选一个安装范围。
2. 跨项目使用时复制到用户主目录的 `.agents/skills/`。仅限当前项目时复制到项目根目录的 `.agents/skills/`。例如 `.agents/skills/blender-anime-hair/SKILL.md`。不要把整包外层复制进去，也别重复安装同名技能。
3. **升级**前先清点用户和项目目录里的同名旧版，留意以前装在 `.codex/skills/` 的副本。备份完整旧目录到技能搜索路径以外，单独保留本地改动。验证新目录后在原安装位置整目录替换，避免把过时脚本混进新版。需要回退时把本次新目录移出搜索路径，再还原备份。
4. 在目标项目中检查五份技能的 `metadata.version`，本版均为 `"1.0.0"`。在 Codex CLI 或 IDE 扩展使用 `/skills` 或输入 `$` 查找。若未识别，核对嵌套层级、名称冲突和启用状态，再重启 Codex。[技能安装与调用说明](https://learn.chatgpt.com/docs/build-skills)

也可以直接把压缩包交给本地 Codex，并说明需要的范围。

> 将这个技能包安装到用户级技能目录，保留脚本和参考资料。若有同名旧版，先比对并在搜索路径外备份，再用新版替换。检查版本、目录结构和实际可发现性，列出尚未验证的内容。

## 制作和复验

只改一处时直接选对应技能。制作完整角色时，从中性主图、穿着视图和分件开始。先用网格、轮廓和遮挡定位问题，再从同一候选批量出图。工程重开和导出回放分别验证。

需要独立审查时，按[审查与制作交接表](blender-anime-model/references/review.md)约定单一工程写入方。原图、推断补图与实模分栏。单人也能直接使用，不需要额外的代理或后台任务。

## 建模前核对

保留源图。先分析神态，建立自然睁眼平视、眉唇放松的中性基准，把笑、半睁、垂眸另留作表情目标。若已有体型图和单独的服装图，先合成同一个人的正式穿着主图，从该版本补齐穿着正侧背，再画衣装、发片、配饰与手的结构细节。

按[出图与对齐工作表](blender-anime-model/references/views.md)登记版本和缺项，一图多栏可复用。建模首轮同机位复量肩宽、眼线、侧深和站姿。已有工程只改局部时，复审相关层即可。各篇可独立使用，已有通用 Blender 技能时再按任务配合。

## 五类技能与调用示例

| 技能 | 可以直接发给 Codex 的请求 |
| --- | --- |
| [生图、拆分、制作建模](blender-anime-model/SKILL.md) | `$blender-anime-model` 先重置建模主图表情，合成正式穿着正侧背，画分件与挂点，对齐后分层建模。 |
| [手部制作与优化](blender-anime-hands/SKILL.md) | `$blender-anime-hands` 对齐掌心与手背，量掌长及拇指根位置，检查指向切换到比耶的中间帧。 |
| [头发制作与优化](blender-anime-hair/SKILL.md) | `$blender-anime-hair` 从发缝排出主发束，用侧后视图检查遮挡与发梢，区分纹理、法线和灯光造成的色差。 |
| [动作调整与肢体优化](blender-anime-motion/SKILL.md) | `$blender-anime-motion` 抬膝时锁定支撑脚，用布面采样点检查衣摆的局部让位。另查弯肘、落座和起身的接触。 |
| [面部调整与表情优化](blender-anime-face/SKILL.md) | `$blender-anime-face` 保留已认可的正脸，将垂眸、眨眼和口型分开控制，检查预设切换和慢放中间帧。 |

## 配套工具

工具只依赖 Python 3.9 及以上版本的标准库。输入格式和输出说明见各技能的 `references/` 目录。

| 工具 | 用途 |
| --- | --- |
| [reference_audit.py](blender-anime-model/scripts/reference_audit.py) | 核对中性基准、穿着版次和分件栏位，列出推断、实模误用和待核来源 |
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
