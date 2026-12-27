# 风栖之境 · Aeralis

一个可离线探索的 3D 奇幻山谷。你可以沿麦田小径走上山顶，穿过石桥进入世界树城，也可以跟着飞龙升到树冠上方。

**[下载最小可玩包 · 3.43 MiB](https://github.com/UserRoxyMigurdia/aeralis/raw/refs/heads/main/Aeralis-mini.zip)** · [Blender 大场景与渲染图](Blender/) · [查看源码](src/) · [查看美术资源](docs/美术资源.md)

解压后用开启硬件加速的 Chrome 或 Edge 打开 `风栖之境.html`。模型、贴图、动画和环境声都在这个文件里，无需安装其他软件。精简版压缩了资源，保留了全部地点与操作。

![麦风原野，远处是山顶钟楼和世界树](docs/麦风原野.jpg)

## 第一趟旅程

从麦田向白石钟楼出发，跟着木栏和路灯穿过城门。从教堂左边绕到后方，沿石拱桥走向世界树。过桥进入环枝长街，沿石砖路向上走，便能从树冠下俯瞰山谷。

按 **P** 可以从麦田开始一趟约 86 秒的循环游览。拖动画面或按移动键即可接手。途中按 **T** 切换到黄昏，按 **M** 听鸟鸣和风声。环境声默认关闭。

![世界树城的螺旋长街与飞龙](docs/世界树城.jpg)

| 操作 | 键鼠 |
| --- | --- |
| 移动、加速 | WASD 或方向键、按住 Shift |
| 环视、调整视野 | 鼠标按住拖动、滚轮缩放 |
| 步行与自由飞行 | F |
| 飞行升降 | 空格或 E 上升，Q 或左 Ctrl 下降 |
| 直达观景点 | 1 麦风原野、2 白石钟楼、3 世界树城、4 环枝长街、5 云端花冠 |
| 开始或停止游览 | P |
| 切换白昼和黄昏 | T |
| 开关环境声 | M |
| 隐藏或显示界面 | H |
| 查看操作、退出游览 | ?、Esc |

触屏可用左侧摇杆移动、右手拖动环视。飞行时按右侧加减号升降。主要测试环境是 Windows 版 Chrome。

## 世界的范围

这是一个以风景和自由探索为主的连续 3D 场景。建筑以外观为主，暂未设计室内、剧情、任务或战斗。地形、桥面和环道支持落脚，建筑和大树使用简化的步行碰撞。栏杆、装饰和所有树枝没有逐一做碰撞，自由飞行能穿过建筑，贴近观察时可能看见模型相交。远树、叶簇、麦穗、野花和云层混用了贴片和几何模型。游览时可随时用数字键回到观景点。

## 开发与验证

项目使用 Node.js 24、Vite 和 Three.js。以下命令适用于 Windows PowerShell，其他平台可将 `npm.cmd` 换成 `npm`。

```powershell
git clone https://github.com/UserRoxyMigurdia/aeralis.git
Set-Location aeralis
npm.cmd ci
npm.cmd run dev -- --host 127.0.0.1 --port 5184
```

在第二个终端运行以下命令。自动化检查使用本机安装的 Chrome，路径检查连接上面的开发服务。

```powershell
npm.cmd run build
npm.cmd test
npm.cmd run test:paths
```

构建会写出常规静态网站 `dist/` 和可直接打开的完整离线版 `风栖之境.html`。若要自己制作精简包，请先安装 FFmpeg，再运行 `npm.cmd run mini`。生成的 `风栖之境-最小可玩包.zip` 不会覆盖仓库中的 `Aeralis-mini.zip`。

| 源码 | 作用 |
| --- | --- |
| `src/world.ts` | 加载本地 glTF、材质、空间分组和实例化绘制 |
| `src/land.ts` | 高度场、田野、小径、山岭、天空、日照和阴影 |
| `src/city.ts` | 主树、枝干、连续螺旋街道、拱桥与步行高度 |
| `src/village.ts`、`src/details.ts` | 教堂、钟楼、农舍、灯具与花坛 |
| `src/flora.ts`、`src/skylife.ts` | 树木、麦浪、动物、飞龙与云层 |
| `src/travel.ts` | 键鼠、触屏、观景点、自动游览路线 |
| `tools/check.mjs`、`tools/paths.mjs` | 离线交互检查、主要路径与障碍物采样 |
| `tools/tour.mjs` | 由 Chrome 录制画布中的自动游览，输出到 `.test/world.webm` |

## 许可与资源

项目原创代码采用 [MIT 许可证](LICENSE)。第三方库、模型和贴图沿用各自的许可。资源出处、生成贴图的提示词和环境声说明见 [美术资源](docs/美术资源.md)。

当前下载包 `Aeralis-mini.zip` 的 SHA-256 校验值为 `47e126ccb0ce5568ac2fb9aa6aaedfa6dcf7be16fe214e6b4cfd3dea652dac04`。
