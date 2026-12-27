# 风栖之境 · Unreal Engine 5.9 工程

本目录保存从 `Blender/UE5_Cities/` 的 9 个 GLB 分区重建并验收 UE 5.9 动态关卡 `AeralisValley` 的脚本与工程配置。`Content/`、`Saved/`、`Intermediate/`、`DerivedDataCache/`、`Binaries/` 和转换生成的 `Assets/Audio/` 均不纳入版本控制。

## 启动游览

直接运行 `Aeralis\Fly.cmd`（默认查找 `UE_59_ROOT`、`D:\Epic\UE_5.9` 或 `%ProgramFiles%\Epic Games\UE_5.9`），或用 UE 5.9 打开 `Aeralis\Aeralis.uproject` 后运行。

## 从 Blender 导出结果重建

前置步骤：先运行 `node tools/fetch_pbr.mjs` 获取 `public/world/pbr/` 中的 27 张 CC0 PBR 贴图与无缝水面法线图，运行 `Blender/make_ue_props.py` 生成轻量 3D 草丛与光尘网格，再按 [Blender/README.md](../Blender/README.md) 导出 `Blender/UE5_Cities/`（9 个 GLB 与 `manifest.json`）。若本地已有旧关卡，请先清空 `Aeralis\Content\Maps\AeralisValley.umap` 与生成的 `Content\` 子目录，再运行：

```powershell
powershell -ExecutionPolicy Bypass -File Unreal\rebuild.ps1
```

若引擎不在 `D:\Epic\UE_5.9`，传入 `-EngineRoot <路径>`。脚本依次调用：

| 脚本 | 作用 |
| --- | --- |
| `build_level.py` | 创建 `AeralisValley` 关卡，布置太阳、大气、体积云、高度雾、6 台相机和出生点，并通过 Interchange 导入全部 9 个 GLB 分区 |
| `finish_materials.py` | 导入 `public/world/pbr/` 全部 27 张 1K CC0 PBR 贴图，编译 8 个自定义主材质，并将对应分区材质实例重新指向新主材质与开启 `MATUSAGE_NANITE`（使用 `-AllowCommandletRendering` 编译） |
| `setup_living_world.py` | 部署完整动态世界：飘移体积云 `MI_AeralisCloud`、HISM 3D 草丛散播、金色光尘 ISM、用自带骨骼动画的飞龙/飞鹰替换静态快照、创建 120 秒无缝循环 `LS_WorldLife`（驱动 6 条飞龙、16 只飞鹰和 7 副风车扇叶），并导入循环环境风声 `SW_ValleyBreeze` |
| `check_level.py` | 独立重载已保存关卡，核对 9 分区 actor 数量、8 个主材质零编译错误、135 个重定向材质实例、全部动态生物/风车/序列/草丛/光尘/音频与相机 Rig |

运行日志分别写入 `build.log`、`materials.log`、`living.log` 与 `check.log`（已忽略提交）。

## CC0 PBR 主材质体系（`/Game/Materials/`）

| 主材质 | 着色/混合 | 用途与动态特性 |
| --- | --- | --- |
| `M_AeralisGrass` | `DefaultLit` / Opaque | 双尺度世界坐标混合（防平铺），CC0 `Grass004` + `leafy_grass` + `aerial_grass_rock` / `grass_path_2`，供 `sod0–4`、`loam` 使用 |
| `M_AeralisPBR` | `DefaultLit` / Opaque | 完整 CC0 Diffuse / NormalDX / ARM，供 `bark`（`bark_willow`）、`oak`（`rough_wood`）、`path`（`cobblestone_floor_08`）使用 |
| `M_AeralisFoliage` | `TwoSidedFoliage` / Opaque | `fol00–fol33` 叠加 CC0 `Moss002` 纹理与法线、暖色背光 SSS、双频 WPO 风动 |
| `M_AeralisCrop` | `TwoSidedFoliage` / Masked | 麦田与野花，底部 `UV.y=1` 锁根的二次方 WPO 麦浪晃动 + 阳光明暗波纹 |
| `M_AeralisGrassTuft` | `TwoSidedFoliage` / Opaque | `SM_GrassTuft` 3D 草丛（HISM），CC0 `Grass004` + 根尖渐变 + 锁根同步微风 WPO |
| `M_AeralisCloth` | `DefaultLit` / Opaque | 仅用于 `wine`（旗帜、幡旗、船帆），双面急促风中波纹 WPO |
| `M_AeralisWater` | `DefaultLit` / Opaque | `Bluewater` 河面，双层交叉滚动无缝 `water_nor_dx` 法线 + Fresnel 青绿-天蓝反射 |
| `M_AeralisDust` | `Unlit` / Additive | `SM_DustMote` 金色浮尘（ISM），柔和径向光斑 + 缓慢闪烁与三维漂浮 WPO |

## 最近一次完整动态版验收结果

- 引擎版本：`5.9.0-61469031+++UE5+Release-5.9`
- 静态网格 Actor：`3162`（9 分区与 manifest 核对一致；原 `03_TreeDistrict` 53 个和 `04_Abbey` 21 个静态飞龙/鹰快照已替换为实时骨骼动画 Actor）
- 材质检查：`Masters OK 8 errors {}`、`Reparented checked 135 wrong []`、`Missing geometry [] Missing materials []`、`cloud_mat /Game/Materials/MI_AeralisCloud.MI_AeralisCloud`
- 动态生物：`Dragons 6`（`sun_Anim`）+ `Eagles 16`（`eagleFlying`），共 `22` 个 `SkeletalMeshActor`，全部开启循环播放
- 机械与序列：`Windmills 7`（全部 `MOVABLE`），`WorldLifeSequence`（`LS_WorldLife`，`auto_play=True`，`loop_count=-1`，`bindings 29`）
- 植被与氛围：`AeralisGrassScatter` HISM `4925` 株 3D 草丛、`SunlitDustMotes` ISM `620` 粒金色光尘、`ValleyBreeze`（`SW_ValleyBreeze`，`looping=True`）
- 场景 Rig：`CameraActor: 6`、`PlayerStart: 1`、9 座钟楼锚点匹配，`check.log` 以 `VERIFIED` 结束
- 注：无头命令运行期间 UE 5.9 偶发非致命的 Chaos `Handled ensure` 或瞬时 Windows `PackageSaveHash` 文件锁提示，`rebuild.ps1` 会检查日志完成标记并放行至独立重载验收 `check_level.py`。
