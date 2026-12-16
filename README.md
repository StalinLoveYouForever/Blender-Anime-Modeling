# Blender Anime Skills

五份面向 Codex 的三渲二角色制作技能。适用于从设定图开始建模，也可以单独处理已有角色的局部比例、骨架、衣料、发片或表情问题。每份技能包含一份操作流程、技术参考和可离线运行的 Python 练习。

## 快速开始

1. 从下表选择所需目录，把整个目录复制到项目根目录下的 `.agents/skills/`。如果希望跨项目使用，复制到用户主目录下的 `.agents/skills/`。保留同名旧版的备份。
2. 检查路径，例如 `.agents/skills/blender-anime-hair/SKILL.md`。文件旁边应有 `agents`、`references` 和 `scripts`，不要多套一层同名目录。
3. 在项目目录启动 Codex。CLI 或 IDE 扩展可用 `/skills` 检查列表，输入 `$` 选择技能并描述预期结果。未识别时核对目录后重启会话。[技能安装与调用说明](https://developers.openai.com/codex/skills/)
4. 有原工程时提供副本、目标版本与验收角度。没有工程时可先做下面的离线练习。

## 五类技能与调用示例

| 技能 | 可以直接发给 Codex 的请求 |
| --- | --- |
| [生图、拆分、制作建模](blender-anime-model/SKILL.md) | `$blender-anime-model` 以我提供的主图为准，统一正侧背视图的比例，先标出可动部件与受力点，再分层建模。 |
| [手部制作与优化](blender-anime-hands/SKILL.md) | `$blender-anime-hands` 对齐掌心与手背，量掌长及拇指根位置，检查指向切换到比耶的中间帧。 |
| [头发制作与优化](blender-anime-hair/SKILL.md) | `$blender-anime-hair` 从发缝排出主发束，用侧后视图检查遮挡与发梢，区分纹理、法线和灯光造成的色差。 |
| [动作调整与肢体优化](blender-anime-motion/SKILL.md) | `$blender-anime-motion` 抬膝时锁定支撑脚，用布面采样点检查衣摆的局部让位。另查弯肘、落座和起身的接触。 |
| [面部调整与表情优化](blender-anime-face/SKILL.md) | `$blender-anime-face` 保留已认可的正脸，将垂眸、眨眼和口型分开控制，检查预设切换和慢放中间帧。 |

### 不用模型也能试

把这个请求交给装有头发技能的 Codex。

> $blender-anime-hair 运行导线检查示例，找出前后次序翻转的位置。按技术页修正示例的副本，给出前后对照。

示例故意在第 2 号采样点交错，从 0 开始计数。修正后检查 `reversed`、`too_close` 和 `turns`。中心线结果只筛查候选问题，仍需在模型中检查发片宽度、边缘和视角。

## 工具与自测

示例脚本使用 Python 3.9 或更高版本的标准库。无需网络、账户、模型或第三方依赖。在仓库根目录执行下列命令。部分系统使用 `python3` 或 `py -3`。

```sh
python -B tools/smoke_test.py
```

成功时末行应为 `PASS 5 skills, 8 examples`。部分练习的目的就是检出有问题的输入。

| 工具 | 练习内容 |
| --- | --- |
| [loft.py](blender-anime-model/scripts/loft.py) | 从有序截面建立体块并可选写出 OBJ |
| [fit_palm.py](blender-anime-hands/scripts/fit_palm.py) | 同侧手的局部基底、拇指根投影、掌长与尺度拟合 |
| [hair_guide.py](blender-anime-hair/scripts/hair_guide.py) | 发束中心线前后次序、间隙和折角 |
| [spring_chain.py](blender-anime-hair/scripts/spring_chain.py) | 固定发根，测回摆、段长和碰撞净距 |
| [pose_audit.py](blender-anime-motion/scripts/pose_audit.py) | 检查已采样的接触窗口、滑移、穿入与悬空 |
| [cloth_proxy.py](blender-anime-motion/scripts/cloth_proxy.py) | 试算代理布片与胶囊碰撞，筛查异常折回 |
| [expression_mix.py](blender-anime-face/scripts/expression_mix.py) | 将预设、视线和口型输入转换为形态键权重 |
| [seam_check.py](blender-anime-face/scripts/seam_check.py) | 对比成对边界点的位置、颜色、法线和描边 |

也可以进入任意技能目录，运行 `python -B scripts/脚本名.py --demo`。输入格式与输出解释在各自的 `references/` 中。

## 使用范围

- 自行提供有权使用的设计和模型。生成参考图需要相应的绘图工具，编辑、渲染和回读角色需要 Blender 或目标播放器。技能包里只有流程、示例和检查工具。
- 手部篇保留匿名实测尺寸及测量口径。所有数值均为练习或比例分析的参考。更换目标时重新测量。
- 局部修形、预计算模拟和实时物理分别验收。离线脚本通过不能证明具体模型没有穿插。实际交付请核查固定机位、多视图、过渡帧和目标格式的回读结果。
