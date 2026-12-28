# 潮汐之上 · 将五个场景导入风见町

风见町使用原作穿越版的五条航线。每条持续 60 秒，玩家可在航拍结束后回到出发点继续漫游。日常游玩、预览和打包直接使用 [game/realms/](../game/realms/) 里的转换结果。只有修改网格、贴图、航线或飞龙动画时才需要重新导出。

## 选择源文件

| 目标 | 需要的文件 |
| --- | --- |
| 查看场景生成、动画和渲染逻辑 | 仓库中的 [studio/](../studio/)，含脚本、着色器、镜头控制点和材质说明。 |
| 直接在 Blender 中编辑 | [v2.2.0 发布页](https://github.com/aib-abc/kazemachi/releases/tag/v2.2.0) 中对应编号的 Blender 工程。建议使用 Blender 4.2，可在场景列表切换穿越版、入画版和原画机位。 |
| 重建游戏数据 | 同一发布页中的建模源文件包，含图像、NPZ 网格、预计算数据和匹配的脚本。每个场景的两条逐帧相机轨迹另有 CSV 可供对照。 |

公开工程已清理本机路径并移除音轨。Blender 的修改不会自动回写 NPZ。请在完整源文件包的工作副本中修改几何和控制点，保留原始数据用于对照。制作与检查离线画面的步骤见[工作室说明](../studio/工作室说明.md)。

## 对照五条航线

| 地图 ID | 场景 | 约长 | 最低海拔 | 取景提示 |
| --- | --- | ---: | ---: | --- |
| `tide1` | 骨拱入港 | 1,036 米 | 1.06 米 | 19 秒穿过骨拱水线，39 秒进入钟室。 |
| `tide2` | 龙脊长湾 | 1,119 米 | 1.24 米 | 24 秒穿过肋骨，38 秒从眼眶望见白帆。 |
| `tide3` | 花巷见帆 | 875 米 | 0.99 米 | 23 秒在花巷远眺白帆，33 秒飞过龙脊桥。 |
| `tide4` | 风过白阶 | 1,014 米 | 1.19 米 | 26 秒越过教堂，36 秒从白阶望向海面。 |
| `tide5` | 洞天龙吟 | 1,214 米 | 1.14 米 | 22 秒在洞口见龙，29 秒追到翼边，44 秒穿过海蚀拱。 |

以上数据由 [trajectory.py](../studio/trajectory.py) 按每秒 60 次采样得到。海拔从海平面量起。时间点可在[分镜表](../studio/flightbook.json)中查阅。

## 重新导出

以下 PowerShell 示例在仓库根目录运行。将源文件包解压到独立目录，按实际位置替换第一行，确保 `$studio` 直接包含 `controls`、`work`、`tex` 和 `beasts.py`。使用 64 位 Python 3.9 的独立环境即可。游戏导出无需启动 Blender 或原影片渲染器。

```powershell
$studio = (Resolve-Path "..\Tide-Studio\studio").Path
$env:PYTHONUTF8 = "1"
python -m pip install numpy==1.26.4 scipy==1.13.1 opencv-python==4.11.0.86 Pillow==10.2.0 numba==0.59.1 fast-simplification==0.1.12
python tools/tide.py "$studio"
python tools/tide_dragon.py "$studio"
```

命令会覆盖 `game/realms/` 中对应文件。两步可以独立运行。

- [tide.py](tide.py) 导出 `tide-1.bin` 至 `tide-5.bin` 和共享的 `tide-paint.bin`。只改了个别场景或航线时，例如第三、五景，可运行 `python tools/tide.py "$studio" 3 5`，此时保留原有的共享纹理包。修改共享纹理后请省略场景编号。
- [tide_dragon.py](tide_dragon.py) 生成 `tide-dragon.bin`。默认按 60 Hz 重新求值。已有匹配的 `posepack.py` 缓存时，可以附加 `--cache "$studio\work\motion5\dragon_local.npy"`。修改过飞龙形体或振翼动作时请重算缓存或省略此参数。
- 游戏的 `tide-score1.bin` 至 `tide-score5.bin` 单独保存五段航拍声音，以上脚本不改动这些文件。游戏中的「环境音」开关控制航拍声音。

## 坐标、镜头与材质

- **坐标**　原作按东、北、上记录 `(x, y, z)`，换算到 Three.js 为 `(x, z, -y)`，单位为米。所有场景、船、相机和飞龙共用这一规则。
- **镜头**　[controls/](../studio/controls/) 中 `flight1.json` 至 `flight5.json` 的每行依次为秒数、东向坐标、北向坐标、海拔、从正北顺时针算起的航向、仰角、右滚角和竖向视场角。角度单位为度。修改时保留连续的航向角和严格递增的时间。运行时在 0 至 60 秒之间用自然三次样条求值，横屏时相应调整视场角。每图 8 个落脚点的取样时间见 [tide-world.js](../game/tide-world.js) 的 `stops`。
- **网格**　`work/area1` 至 `work/area5` 中的 `world.json` 列出各批次。每个 NPZ 的 `v` 存位置、法线、UV、顶点色、材质编号和动作参数，`f` 存三角面索引。材质编号见 [surface.py](../studio/surface.py)。导出时按类别简化，石阶采用细修前的 `part` 网格。逐块量化顶点，三角面用 16 位差分索引。修改建筑时同步检查 `parcels.json` 和 `buildings.json` 中的碰撞范围。
- **表面与照明**　共享纹理包收录 `surfaces`、`town`、`strata`、`leaves`、`nimbus`、`spire`、`vault` 七张绘画贴图。各场景另存 2048 × 2048 日影深度和 1024 × 1024 距岸图。海水、天空和地表由 [tide-render.js](../game/tide-render.js) 实时着色。岸线变更后先在完整工作副本的 `studio` 目录运行 `python shoremap.py` 再导出。
- **飞龙**　第五景的 `aurea.png` 跟模型一起存放。飞龙保留 23,555 个顶点、40,410 个三角面。身体使用 24 组形变数据，翼骨和翼膜由 [tide-dragon.js](../game/tide-dragon.js) 实时计算。原片开头 15 秒的相机在洞内，游戏为洞外的飞龙补了一段高空回航，让自由飞行时看到的动作能连续循环。

## 在游戏中检查

在仓库根目录启动本地服务器。

```powershell
python -m http.server 8000 --bind 127.0.0.1 --directory game
```

打开[洞天龙吟 · 近身振翼](http://127.0.0.1:8000/?map=tide5&spot=4)。`map` 对应上表 ID，`spot` 从 0 到 7。先看落脚点朝向与高度，启动「航拍 · 60 秒」检查运动和音画配合，途中退出再检查自由移动。改过航线时，请逐一复核八个落脚点和经过的窄巷、拱门与洞壁。

桌面单文件可用 `node tools/desktop.cjs` 重新生成。安卓打包步骤见[构建说明](../android/构建说明.md)。
