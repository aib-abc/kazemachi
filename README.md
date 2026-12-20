# 风见町 · Kazemachi

**项目作者**　[aib-abc](https://github.com/aib-abc) · gpt6.3astra

一款用 Three.js 制作的日式动画风格 3D 漫游应用。沿四谷的红扶手走下石阶，在海边等一班电车，或飞上屋顶看城市入夜。安卓和桌面浏览器均可离线游玩。

> 作者免费发布本项目，不以营利为目的，倡导仅用于学习交流。**[MIT 许可](LICENSE)仅适用于作者有权许可的原创代码，允许商用。**
>
> **角色、模型、美术等素材不随代码授权。** 第三方素材归各自权利人，项目作者不拥有这些素材的版权，也不能代为授权。转发整包或复用素材前，请先核实权限并阅读[素材清单与免责声明](NOTICE.md)。

**[直接下载安卓 APK](https://github.com/aib-abc/kazemachi/releases/latest/download/Kazemachi.apk)** · [下载电脑离线版](https://github.com/aib-abc/kazemachi/releases/latest/download/Kazemachi-desktop.html) · [观看演示视频](https://github.com/aib-abc/kazemachi/releases/download/v1.0.0/Kazemachi-tour-1080p.mp4)

[最新版本](https://github.com/aib-abc/kazemachi/releases/latest) · [操作指南](使用说明.md) · [实测截图](安卓实测/)

| 四谷坂道 | 水镜湖 | 雨音庭园 |
| --- | --- | --- |
| ![石阶与落樱](安卓实测/地图_1.png) | ![黄昏的鸟居](安卓实测/地图_2.png) | ![细雨中的朱桥](安卓实测/地图_3.png) |
| **晴空新宿** | **汐见海岸** | **朝雾小镇** |
| ![屋顶花园](安卓实测/地图_4.png) | ![海滨道口](安卓实测/地图_5.png) | ![朝雾家](安卓实测/地图_6.png) |

## 2.1 · 东京访景与御龙

点左上角地名，进入「东京访景」。在新宿御苑听雨，或站在高圆寺的站台上，点左上角的年份，看看百年后同一处的风景。以下三张截图来自 Android 14 模拟器。

| 青時雨 · 新宿御苑 | 高圆寺站 · 2026 | 高圆寺站 · 2126 |
| --- | --- | --- |
| ![休憩亭与池岸](安卓实测/青時雨.png) | ![黄昏的站台](安卓实测/高圆寺站2026.png) | ![藤蔓与水没的铁道](安卓实测/高圆寺站2126.png) |

### 引用与致谢

- 感谢 **[2youg1 / ame-garden](https://github.com/2youg1/ame-garden)** 整理新宿御苑的测绘数据。青時雨依据东京都数字服务局的 [CC BY 4.0 测绘数据及上游加工结果](https://github.com/2youg1/ame-garden/blob/main/DATA.md)重建园地、树冠与亭子。未打包上游 GPL 渲染器。
- 感谢 **[Norio Shimizu / tokyo-platform](https://github.com/norio/tokyo-platform)** 提供两个年代的站台、列车和街景。为移动端转换了几何与纹理，沿用风见町的角色、操作和声音。[原作在线体验](https://norio.github.io/tokyo-platform/) · [上游素材清单](https://github.com/norio/tokyo-platform/blob/main/CREDITS.md) · [上游 MIT 许可](game/TOKYO-PLATFORM-LICENSE.txt)
- 两个项目的原作及第三方素材归各自权利人。具体版本、文件、许可、修改和素材作者见[来源与致谢](NOTICE.md#东京访景的来源与致谢)。游戏内可在「设置 → 常规 → 来源与致谢」查看摘要。

### 两种水龙和城墙火炮

| 乘龙飞过起始之镇 | 炮弹击中城门市街的屋顶 |
| --- | --- |
| ![乘龙行](电脑实测/mount.jpg) | ![城墙火炮](电脑实测/cannon.jpg) |

- **御水龙**　默认「元素」第 3 槽。拖动控制龙头，推摇杆加速。撞到障碍或敌人会炸开，也可以再次按 3 提前引爆。
- **乘龙行**　切到「御龙」第 2 槽，骑龙自由飞行。点「下龙」解除骑乘。
- **城墙火炮**　在希干希纳区任一地图前往「城墙炮位」，点「操作火炮」或按 X，拖动瞄准后开炮。命中的屋顶会爆炸、燃烧，随后恢复。
- **异域转移**　「潮汐」第 3 槽发射转移弹，命中才会将对手送到本地图的随机位置。对练敌人会升空追击。设置中可以单独关闭环境音或法术音与炮声。

## 漫游与对战

| 城墙上的单人对练 | 局域网测试中迎面而来的海啸 |
| --- | --- |
| ![城墙对练](安卓实测/城墙对练.png) | ![海啸命中](安卓实测/海啸命中.png) |

| 城门市街 | 墙内一日 | 麦风里 | 风起环城 |
| --- | --- | --- | --- |
| ![城门](game/places/gate.jpg) | ![喷泉广场](game/places/day.jpg) | ![风车](game/places/wheat.jpg) | ![观星台](game/places/citadel.jpg) |
| **浮游城** | **起始之镇** | **湖畔木屋** | **迷宫区** |
| ![云上全景](game/places/castle.jpg) | ![转移门](game/places/origin.jpg) | ![木屋](game/places/cabin.jpg) | ![青焰大厅](game/places/labyrinth.jpg) |

点左上角地名，在四个区域的 17 张地图、199 个落脚点之间自由漫游。可在第一、第三人称之间切换，步行或飞行，体验落樱、初夏、黄昏、星夜和细雨。

- **单人对练**　点右上角双剑或按 U，从当前地图开战。每局两分钟，生命耗尽即结束。
- **安卓局域网双人对战**　双方安装同一版本并连接同一可信 Wi-Fi。房主创建房间，另一人填入显示的地址和六位配对码。游戏不提供公网匹配。
- **魔法书**　点书本或按 L，将 14 种法术编入三组快捷栏。点底部组名或按 G 切换。第二组含沧海啸、回归阵、异域转移和闪现。

## 自定义操作

在右上角打开设置，或按 **P**。默认向右拖向右看，向上拖抬头。「方向」可以独立反转镜头和摇杆的横纵轴，或切回旧版镜头。「触屏布局」可以拖动、缩放按键并左右互换。「键盘改键」支持 24 项操作的主键和备用键。

## 运行

- **安卓**　安装发布页的 APK。需要 Android 8.0 及以上和支持 WebGL 2 的系统 WebView。扩展地图需要支持 DecompressionStream 的较新 WebView。「安卓实测」截图来自 Android 14 模拟器，骑龙和火炮截图来自桌面 WebGL。
- **电脑**　下载发布页的单文件 HTML，用 Chrome 或 Edge 打开。按 WASD 移动，拖动鼠标环视，F 飞行，V 切换人称，M 选择地图。
- **开发**　在仓库根目录运行 `python -m http.server 8000 --bind 127.0.0.1 --directory game`，打开 [本地预览](http://127.0.0.1:8000/)。安卓打包见[构建说明](android/构建说明.md)。

## 许可与责任

软件按现状提供，不保证无错误或适配所有设备。使用者对自己的修改和传播行为依法负责。在适用法律允许的范围内，作者对由此造成的损失不承担责任。法律规定不得免除的责任除外。

[完整声明与素材来源](NOTICE.md) · [Three.js 许可证](game/THREE-LICENSE.txt) · [署名更正或权利反馈](https://github.com/aib-abc/kazemachi/issues/new)
