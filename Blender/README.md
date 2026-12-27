# 风栖之境 · 山谷与世界树

这是独立的 Blender 美术工程。浏览器里的游戏仍使用原场景和操作方式。

| 树心城 | 麦风原野 |
| --- | --- |
| ![树心城仰视](views/Aeralis1.png) | ![麦田通往修道院](views/Aeralis2.png) |

![跨河通往教堂的长路](views/Aeralis3.png)

## 打开场景

用 Blender 5.3.1 制作。建模单位为米，Z 轴向上。贴图已打包进生成的两个工程，单独复制任一文件也可查看。

- `Aeralis_Massing.blend` 保留地貌、主干、树冠体块、空中桥廊、城墙和教堂，适合先改轮廓和比例。
- `Aeralis.blend` 展开为 21 个集合，对应两座主城与沿河道路基础版。
- `Aeralis_Cities.blend` 在基础版上通过 `boroughs.py` 扩展了地面城区（共 29 个集合、6 台相机、408 座新建地标与街区建筑，含南门区 `47 • South gate | Lantern district`），并通过 `foliage.py` 将树木、灌木、螺旋街边垂藤、世界树冠和远景林带全部替换为不透明实体几何叶团。主场景第 1–6 帧依次切换 6 台相机；切换右上角场景到 **Panorama • 两城全景** 可用 3–6 帧的横幅视角。
- 首次载入材质可能需要编译着色器。显存紧张时按 Z 切换到实体模式，或暂时隐藏 11、16、25、30 号集合。
- 三个文件由同一套脚本分别生成，手工修改前请另存。重新运行生成命令会覆盖对应的同名文件。

## 场景尺度和分层

地形约 7.77 × 6.25 千米，精细布景集中在两个主视角和沿途。世界树冠最高点海拔约 1,117 米，螺旋街道爬升 712.5 米，每圈是独立网格。教堂尖顶海拔约 204 米。树心和修道院相距约 1.65 千米。

| 集合编号 | 编辑内容 |
| --- | --- |
| 00、01、02 | 三台相机、太阳、天空、云、河谷地形 |
| 10–13 | 树根、树冠、19 圈长街、外环及桥拱 |
| 14–18 | 根部街区、住宅、空中花园、木平台、飞龙 |
| 20–26 | 麦田小路、城堡、教堂、村舍、树林、麦穗与花、旅人和牧群 |
| 30 | 沿河林带、长路和渡河桥 |

房屋和树木多为共享网格的独立对象。改动网格前可按需先建立单用户副本。树叶、麦穗、云和远林使用透明贴片，近看会有交叉或穿插。动物与飞龙为静态姿势。可在 [原始资源](../public/world/) 中找到飞龙的骨骼动画。人物是尺度参照，建筑主要制作了外观。螺旋和地形尚未逐段完成可行走性检查。

## 几何植被（`foliage.py`）

橡树、灌木、棚架与螺旋街边垂藤、世界树冠以及远景林带均已去除透明贴片（`leaf0–3` 与 `stand`），改用不透明几何叶团与自定义径向法线：

- 橡树与灌木以收窄的深色内芯配合双层折叠叶片包裹，法线按叶团径向与叶片朝向混合，在 Cycles 和 glTF/UE 中保持柔和体积感与清晰剪影。
- 螺旋长街边缘的垂藤由 `fo.vine` 生成折叠叶片垂帘；世界树冠采用偏扁平的层叠叶团（`core=1`）。
- 远景林带由 `fo.grove` 生成带树干的三簇深绿树冠（单棵约 75 面），避免贴片交叉或亮绿球体感。
- 所有植被颜色通过 16 个不透明材质 `fol00–fol33`（4 组色板 × 4 级明暗）输出，麦穗、野花和云层仍保留透明贴片。

## 交给 UE5

导出脚本按打开的文件自动输出到 `UE5/`（基础版 5 分区）或 `UE5_Cities/`（扩展城区版 9 分区），共用世界原点。请按场景导入，保留各节点的变换。以 1 米对应 UE 中的 100 厘米核对比例。各区包围盒和 Blender 相机参数见对应目录下的 `manifest.json`。

| 文件 | 内容 |
| --- | --- |
| 01_Terrain.glb | 山谷、河流、两城之间的道路和远景林带 |
| 02_Skyroot.glb | 世界树、主街和外环高架 |
| 03_TreeDistrict.glb | 树城建筑、花园、观景台、飞龙 |
| 04_Abbey.glb | 山城、教堂、村庄、围栏、牲畜与人物 |
| 05_Crops.glb | 麦田和路边花带 |
| 06_SkyMarket.glb | 树下城区与市集广场（`--cities`） |
| 07_RiverTowns.glb | 双岸市镇与观星台山丘（`--cities`） |
| 08_MillRoad.glb | 磨坊巷、东门、街巷与旗帜花园（`--cities`） |
| 09_SouthGate.glb | 南门区与灯笼街（`--cities`） |

交换文件内嵌 PNG 或 JPEG，沿用基础色和透明裁剪。镜头雾、云卡、天空、日照与调色仅用于 Blender 预览。扩展城区 `boroughs.py` 已将 7 座风车的扇叶拆分为独立绕局部 `+X` 轴旋转的 `Windmill sails` 网格；`make_ue_props.py` 额外生成用于 UE 5.9 实例化散播的轻量 `SM_GrassTuft.glb`（60 三角面）和 `SM_DustMote.glb`（4 三角面）。9 分区 UE 5.9 工程的 CC0 PBR 升级、完整动态世界构建与验收见 [Unreal/](../Unreal/)（`rebuild.ps1` 与 `Aeralis/Fly.cmd`）。

## 扩展城区预览（`Cities1–6.png`）

| 树心城仰视 | 麦风原野 |
| --- | --- |
| ![树心城仰视](views/Cities1.png) | ![麦田通往修道院](views/Cities2.png) |

| 两城全景 | 树下城区 |
| --- | --- |
| ![两城全景](views/Cities3.png) | ![树下城区](views/Cities4.png) |

| 双岸市镇 | 市集街头 |
| --- | --- |
| ![双岸市镇](views/Cities5.png) | ![市集街头](views/Cities6.png) |

## 从仓库重建

在仓库根目录运行。需要 Node.js、Blender 和 FFmpeg，示例假设命令均在 PATH。首次运行 npm ci 会按根目录锁文件安装依赖。若已有依赖可跳过这一行。

```powershell
npm.cmd ci
node Blender/grow.mjs
blender -b --factory-startup --python-exit-code 1 -P Blender/world.py -- --mass
blender -b --factory-startup --python-exit-code 1 -P Blender/world.py
blender -b --factory-startup --python-exit-code 1 -P Blender/world.py -- --cities
blender -b Blender/Aeralis_Cities.blend --python-exit-code 1 -P Blender/render.py -- --cameras 123456 --prefix Cities --pct 100 --samples 20
blender -b Blender/Aeralis_Cities.blend --python-exit-code 1 -P Blender/export.py
blender -b --factory-startup --python-exit-code 1 -P Blender/verify.py -- --cities
```

`grow.mjs` 复用 EZ Tree 的橡树预设，输出中间网格到 cache。若改动原始贴图，应清掉 cache 里对应的贴图副本再导出。建模和验证脚本使用 Blender 自带的 Python。验证程序会重开工程，检查相机、贴图打包、螺旋分段和地面城区建筑原型，再将各 GLB 逐个导入空白场景，比对对象数量和空间范围。

## 资源与许可

脚本按仓库的 MIT 许可发布。EZ Tree、Poly Haven、Carve、动物模型和生成贴图沿用[资源清单](../docs/美术资源.md)中的来源与许可。渲染图来自本工程，不包含参考原图。

## 螺旋街和飞龙的空间检查

用 Blender 5.3 打开生成好的城区版，按下面的命令独立检查路面和飞行轨迹。命令从仓库根目录执行。

```powershell
& 'D:/Blender 5.3/blender.exe' -b Blender/Aeralis_Cities.blend --python-exit-code 1 -P Blender/check_avenue.py -P Blender/check_flight.py
```

- `clearance.py` 沿车道横断面扫出拱形空间，用 Blender 的 Manifold 布尔运算在交叉的树枝和支墩中留出通道。19 层环路每圈独立，上层外扩给树干和房屋留位置。
- `check_avenue.py` 检查顶面法线、逐圈接缝、外环闭合和 19,608 处净空。采样覆盖车道中央、两侧以及邻近的塔楼和民居。
- `check_flight.py` 从 UE 端的 `flight.py` 读取六条飞龙航线，每半秒检查一次相互间距和主体结构间距，并检查循环接头。该检查不覆盖所有翅尖和装饰物。
