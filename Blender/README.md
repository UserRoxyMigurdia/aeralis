# 风栖之境 · 山谷与世界树

这是独立的 Blender 美术工程。浏览器里的游戏仍使用原场景和操作方式。

| 树心城 | 麦风原野 |
| --- | --- |
| ![树心城仰视](views/Aeralis1.png) | ![麦田通往修道院](views/Aeralis2.png) |

![跨河通往教堂的长路](views/Aeralis3.png)

## 打开场景

用 Blender 5.3.1 制作。建模单位为米，Z 轴向上。贴图已打包进生成的两个工程，单独复制任一文件也可查看。

- `Aeralis_Massing.blend` 保留地貌、主干、树冠体块、空中桥廊、城墙和教堂，适合先改轮廓和比例。
- `Aeralis.blend` 展开为 21 个集合。主场景在时间线第 1 帧看树城，第 2 帧看麦田。切换右上角场景到 **Panorama • 两城全景** 可用横幅相机看整座山谷。按数字小键盘 0 可退出或进入相机视图，按 F12 渲染。
- 首次载入材质可能需要编译着色器。显存紧张时按 Z 切换到实体模式，或暂时隐藏 11、16、25、30 号集合。
- 两个文件由同一套脚本分别生成，手工修改前请另存。重新运行生成命令会覆盖对应的同名文件。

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

## 交给 UE5

导出脚本生成的五个 GLB 分区共用世界原点。请按场景导入，保留各节点的变换。先导入地形，再加载树城和教堂，最后单独评估近景作物。以 1 米对应 UE 中的 100 厘米核对比例。不要逐个分区居中。各区包围盒和 Blender 相机参数见 `UE5/manifest.json`。

| 文件 | 内容 |
| --- | --- |
| 01_Terrain.glb | 山谷、河流、两城之间的道路和林带 |
| 02_Skyroot.glb | 世界树、主街和外环高架 |
| 03_TreeDistrict.glb | 树城建筑、花园、观景台、飞龙 |
| 04_Abbey.glb | 山城、教堂、村庄、围栏、牲畜与人物 |
| 05_Crops.glb | 麦田和路边花带 |

交换文件内嵌 PNG 或 JPEG，沿用基础色和透明裁剪。镜头雾、云卡、天空、日照与调色仅用于 Blender 预览。在 UE 中需要设置光照和雾，检查叶片与麦穗的双面遮罩，按需做实例化、碰撞、导航和出生点。当前版本尚未在 UE 中实测。

## 从仓库重建

在仓库根目录运行。需要 Node.js、Blender 和 FFmpeg，示例假设命令均在 PATH。首次运行 npm ci 会按根目录锁文件安装依赖。若已有依赖可跳过这一行。

```powershell
npm.cmd ci
node Blender/grow.mjs
blender -b --factory-startup --python-exit-code 1 -P Blender/world.py -- --mass
blender -b --factory-startup --python-exit-code 1 -P Blender/world.py
blender -b Blender/Aeralis.blend --python-exit-code 1 -P Blender/render.py -- --cameras 123 --prefix Aeralis --pct 100 --samples 20
blender -b Blender/Aeralis.blend --python-exit-code 1 -P Blender/export.py
blender -b --factory-startup --python-exit-code 1 -P Blender/verify.py
```

`grow.mjs` 复用 EZ Tree 的橡树预设，输出中间网格到 cache。若改动原始贴图，应清掉 cache 里对应的贴图副本再导出。建模和验证脚本使用 Blender 自带的 Python。验证程序会重开两份工程，检查相机、贴图打包和螺旋分段，再将各 GLB 逐个导入空白场景，比对对象数量和空间范围。

## 资源与许可

脚本按仓库的 MIT 许可发布。EZ Tree、Poly Haven、Carve、动物模型和生成贴图沿用[资源清单](../docs/美术资源.md)中的来源与许可。渲染图来自本工程，不包含参考原图。
