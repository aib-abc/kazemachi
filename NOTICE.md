# 风见町 · 许可、素材权利与免责声明

风见町是一个独立的三维漫游学习项目。作者免费发布本项目，不以营利为目的，倡导仅用于个人学习、技术研究与交流。项目署名表示开发参与情况，不代表参与者拥有所展示角色、模型、美术或其他第三方作品的权利，也不表示相关权利人参与、认可或赞助本项目。

**本项目的 MIT 许可仅覆盖作者有权许可的原创程序代码。项目作者不主张第三方素材的版权，也不代表相关权利人授权。** 公开下载、注明来源或非营利使用本身均不能替代必要的授权。

## 代码可以怎样使用

你可以按照 [MIT 许可证](LICENSE) 使用、修改、分发或销售授权范围内的代码。复制或分发软件及其实质性部分时，请保留完整的版权和许可声明。作者倡导学习交流，不对 MIT 许可的代码附加非商业限制。

第三方代码及其他项目的既有内容沿用各自的许可条件。本项目只能许可有权独立授权的新增代码。若无法确认某段既有内容的许可范围，请先核实来源和授权。

## 潮汐之上的来源

「骨拱入港」「龙脊长湾」「花巷见帆」「风过白阶」和「洞天龙吟」来自项目作者 [aib-abc](https://github.com/aib-abc) 的原创作品《潮汐之上》。五段实时航拍沿用穿越版航线，画面署名为「X：小梦」。

- [建模与渲染源码](studio/)包含场景生成脚本、着色器、飞龙动画和镜头控制点。[v2.2.0 发布页](https://github.com/aib-abc/kazemachi/releases/tag/v2.2.0)提供五套 Blender 工程、参考画、纹理、完整网格和相机数据。公开工程已清理本机路径并移除音轨。
- [移动端转换工具](tools/tide.md)对网格进行分块和简化，压缩纹理、光照数据和飞龙动作。应用使用 `game/realms/tide-*.bin` 中的场景和航拍声音数据，由 `game/tide-world.js`、`game/tide-render.js` 和 `game/tide-dragon.js` 实时呈现。

## 东京访景的来源与致谢

### 青時雨 · 新宿御苑

感谢 **[2youg1 / ame-garden](https://github.com/2youg1/ame-garden)** 整理和公开新宿御苑测绘衍生数据及屋顶拟合结果。使用的上游修订为 [38ecda63e9](https://github.com/2youg1/ame-garden/tree/38ecda63e9b456350306db6445a068742e08687c13a755e9ccfb0227eda4114b)。请参阅上游的[数据加工说明](https://github.com/2youg1/ame-garden/blob/main/DATA.md)和[完整致谢](https://github.com/2youg1/ame-garden/blob/main/docs/credits.md)。

- **原始测绘**　東京都デジタルツイン実現プロジェクト　区部点群データ。提供者为东京都数字服务局（Tokyo Metropolitan Government, Bureau of Digital Services），2023 年测量，2024 年发布，图幅 `09LD1761`。[东京都数据目录](https://catalog.data.metro.tokyo.lg.jp/dataset/t000029d0000000024) · [地理空间信息中心](https://www.geospatial.jp/ckan/dataset/tokyopc-23ku-2024) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- **使用和修改**　上游完成裁剪、局部米制坐标转换、地形插值、池岸和路径标记、树冠分组及屋面拟合。风见町使用 `assets/site.bin` 和 `assets/crown.dat`，以 gzip 重新打包为 `game/realms/ame.bin` 和 `ame-crown.bin`。加载时按游戏性能需求采样、构网、布置植被，在实测区域外延展虚构林地。亭、桥、花草、鱼、水面反射及可游玩逻辑由本项目另行实现。这些改编不代表官方测绘成果或原作者认可。
- **许可边界**　上述东京都测绘衍生数据按 CC BY 4.0 使用。再分发请保留署名、来源、许可链接和修改说明。上游[程序代码采用 GPL-3.0](https://github.com/2youg1/ame-garden/blob/main/LICENSE)，此版本没有并入上游渲染器、查看器、脚本、电影素材或音轨。

### 高圆寺站 · 2026 与 2126

感谢 **[norio / tokyo-platform](https://github.com/norio/tokyo-platform)**（Norio Shimizu）公开两年代的站台场景。[原作在线体验](https://norio.github.io/tokyo-platform/) · [使用的修订 66be307](https://github.com/norio/tokyo-platform/tree/66be30773d9e396975f0b93f82faf935b3d9e141) · [原作素材清单](https://github.com/norio/tokyo-platform/blob/main/CREDITS.md)。

**Copyright (c) 2026 norio**。适用上游 MIT 许可，完整版权和许可文本位于 [game/TOKYO-PLATFORM-LICENSE.txt](game/TOKYO-PLATFORM-LICENSE.txt)，亦随 APK 和离线 HTML 分发。

- **使用和修改**　通过 `tools/station.py` 将上游站台、街区、标识、列车、植物和水域几何转换成 `game/realms/station-*.bin`。风见町的 `game/station.js` 提供 WebGL 运行时、移动端材质、碰撞与对战出生点。切换年代和操控沿用本应用的界面。未引入上游 VRM 人物、摄像头、追踪模型、音频或 WebGPU 后处理。
- **材质**　[Poly Haven · CC0](https://polyhaven.com/license) 的 [Concrete Floor](https://polyhaven.com/a/concrete_floor)（eye-candy.xyz）、[Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001)（Dimitrios Savva、Rico Cilliers）、[Asphalt 02](https://polyhaven.com/a/asphalt_02)（Rob Tuytel）、[Corrugated Iron](https://polyhaven.com/a/corrugated_iron)（Dimitrios Savva、Jenelle van Heerden）与 [Gravel Stones](https://polyhaven.com/a/gravel_stones)（Amal Kumar）。游戏使用经转换和压缩的表面纹理。
- **海报**　原站台工程引用的 [Mount Fuji](https://commons.wikimedia.org/wiki/File:0_fuji.JPG)（Shellparakeet）和 [Spicy miso ramen](https://commons.wikimedia.org/wiki/File:Spicy_miso_ramen.jpg)（Douglas Perkins），均由 Wikimedia Commons 提供，采用 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。

以上两项均为第三方项目。风见町的项目署名不替代原作者署名，也不改变各项数据、代码和美术素材的原有权属与许可。

## 素材与第三方内容

以下列出主要内容及其所在位置，方便核对来源。文件名、项目名和链接只用于识别内容。项目不对尚未核实的权属或授权范围作出保证。

| 内容 | 位置及许可范围 |
| --- | --- |
| 角色与模型 | `game/A77_Toon.glb`、`game/A77_LOD1.glb` 及其涉及的角色设计、原画、造型、动作和内嵌贴图。项目的 MIT 许可不覆盖这些素材。 |
| 场景与美术 | 四谷场景参考实拍照片，并沿用《坂道来信》和[《風の通り道》](https://yotsuya-steps-kaze26.exact-iris-9634.chatgpt.site/)的部分内容。相关文件包括 `game/suga.js`、`game/fronts.js`、`game/finish.js` 和 `game/cloud.jpg`。既有代码和素材不因整合到本项目而获得新的授权。 |
| 扩展地图 | `game/realms/wall-*.bin` 来自随项目提供的《希干希纳区》《墙内一日》《麦风里》和《风起环城》三维导出，`game/realms/ain-*.bin` 来自 Aincrad 的四组场景导出。相关模型、场景设计、原作元素和渲染图的权利归相应权利人，项目作者未对这些素材授予 MIT 或商用许可。 |
| 既有程序 | `game/walls.js` 部分加载、地形及路线逻辑改编自所提供的 Windward Citadel 项目，源文件署名 aib-abc，采用 MIT 许可。 |
| 纹理与展示内容 | `game/plates.js` 内嵌的纹理数据、`game/places/` 中的预览图、`icon.png`、`安卓实测/` 下的截图和演示视频均不随代码按 MIT 授权。其所含第三方作品的权利归各自权利人。 |
| 运行库 | `game/runtime.js` 包含 Three.js 和 GLTFLoader。其许可和版权声明见 [Three.js 许可证](game/THREE-LICENSE.txt)，再分发时请保留。 |

**转发完整应用前请核对素材权限。** APK、离线 HTML 和源码包都可能包含独立受保护的内容。嵌入脚本、转成其他格式或随应用打包，不会扩大素材的许可范围。

如需提取、修改、转载、重新打包、上架、销售或用于广告，请逐项确认相应许可或其他合法依据。无法确认时，请先取得权利人的许可，或移除、替换为有权使用的内容。免费转发同样需要核对。项目作者无权代替第三方授予商用或再分发许可。

## 使用风险与责任

软件按现状提供。作者不保证软件无错误、适合特定用途、与所有设备兼容，或所含内容不涉及第三方权利。请自行评估安装、运行、修改和分发的风险，妥善备份重要数据。

使用者应对自己的修改、发布、经营及其他行为依法负责。第三方修改版、收费服务和再发布版本由其提供者负责。请勿冒用项目作者或素材权利人的名义宣传、收费或声称获得背书。

**在适用法律允许的范围内，作者及相关代码的版权人对因使用、无法使用、修改或分发本软件而产生的损失或索赔不承担责任。** 本声明不排除或限制依法不得免除的责任，也不影响任何权利人依法主张权利。

## 署名更正与权利反馈

如果你是权利人或授权代表，发现来源、署名、许可或使用范围有误，可在 [GitHub Issues](https://github.com/aib-abc/kazemachi/issues/new) 提供涉及的文件路径或发布版本、原作公开链接和希望处理的事项。项目维护者将核实并视情况更正署名、补充许可、替换或移除相关内容。

Issue 对所有人公开。请勿在其中上传身份证件、合同、私人联系方式或未公开的授权材料。
