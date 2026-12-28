# 潮汐之上 · 建模工作室

这里是《潮汐之上》五个场景的建模、动画和渲染源码。原始网格、参考图、材质、光照缓存与可独立打开的 Blender 工程请从 [风见町 v2.2.0 发布页](https://github.com/aib-abc/kazemachi/releases/tag/v2.2.0) 下载。只想在游戏里漫游，直接安装 APK 或打开电脑版即可。

| 想做的事 | 从这里开始 |
| --- | --- |
| 看航线或调整转弯 | [穿越版镜头表](flightbook.json)、[控制点](controls/)、[镜头插值](trajectory.py) |
| 对照原画构图 | [静帧机位](controls/cameos.json)、[入画版镜头表](landbook.json)、[入画航线](landfall.py) |
| 改建筑、骨拱或海洞 | [建筑](architecture.py)、[骨骼](ivory.py)、[洞穴](grotto.py)、[场景顶点与材质](surface.py) |
| 修改铜色飞龙 | [形体](anatomy.py)、[骨翼](beasts.py)、[飞行动画](fliers.py)、[轨迹](controls/dragon.json) |
| 研究海面和光影 | [水面顶点](water.vert)、[海面着色](water.frag)、[场景着色](object.frag)、[渲染器](render.py) |
| 重建 Blender 或离线出图 | 解压发布页的建模源文件包，进入其中的 `studio`，按[工作室说明](工作室说明.md)操作。 |
| 把改动带回游戏 | 在仓库根目录按[场景转换说明](../tools/tide.md)生成 `game/realms/` 中的移动端资源。 |

## 先看镜头

只需安装 NumPy 和 SciPy，就可以在本目录运行 `python trajectory.py` 查看五条穿越航线的长度、高度、速度和滚转角。分析的航线与游戏中的五段「航拍 · 60 秒」共用控制点。

## 开始编辑

需要模型数据时，请将发布页的建模源文件包解压到仓库外的独立目录，保留其中的 `studio/work`、`studio/source` 和 `studio/tex`。脚本按相对路径读写文件，运行前先切换到完整工作副本的 `studio`。按需把这里修改过的脚本复制到该副本的相同位置。原始拍摄参数按文件字节校验，改动脚本、控制点或换行符都会改变校验结果。

Blender 工程可以单独编辑。修改其中的物体或材质不会自动写回源网格或游戏。公开工程已清理本机路径和音轨。素材来源见[项目声明](../NOTICE.md#潮汐之上的来源)。
