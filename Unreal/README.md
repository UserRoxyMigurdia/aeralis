# 风栖之境 · Unreal Engine 5.9 工程

本目录保存从 `Blender/UE5_Cities/` 的 9 个 GLB 分区重建并验收 UE 5.9 关卡 `AeralisValley` 的脚本与工程配置。`Content/`、`Saved/`、`Intermediate/`、`DerivedDataCache/` 和 `Binaries/` 由脚本生成，不纳入版本控制。

## 启动游览

直接运行 `Aeralis\Fly.cmd`（默认查找 `UE_59_ROOT`、`D:\Epic\UE_5.9` 或 `%ProgramFiles%\Epic Games\UE_5.9`），或用 UE 5.9 打开 `Aeralis\Aeralis.uproject` 后运行。

## 从 Blender 导出结果重建

先按 [Blender/README.md](../Blender/README.md) 生成 `Blender/UE5_Cities/`（含 9 个 GLB 与 `manifest.json`）。若本地已有旧关卡，请先清空 `Aeralis\Content\Maps\AeralisValley.umap` 与 `Aeralis\Content\Districts\`，再运行：

```powershell
powershell -ExecutionPolicy Bypass -File Unreal\rebuild.ps1
```

若引擎不在 `D:\Epic\UE_5.9`，传入 `-EngineRoot <路径>`。脚本依次调用：

| 脚本 | 作用 |
| --- | --- |
| `build_level.py` | 创建 `AeralisValley` 关卡，布置太阳、大气、体积云、高度雾、6 台相机和出生点，并通过 Interchange 导入全部 9 个 GLB 分区（关闭碰撞，按分区归入文件夹） |
| `finish_materials.py` | 对导入的材质实例写入 `BaseColorFactor` 着色倍率，并启用 `MATUSAGE_NANITE` 用法标记后保存 |
| `check_level.py` | 在新进程重新加载已保存关卡，核对 9 分区 actor 数量、缺失网格/材质、9 座钟楼锚点高度以及相机/灯光 Rig |

运行日志分别写入 `build.log`、`materials.log` 与 `check.log`（已忽略提交）。

## 最近一次 9 分区验收结果

- 引擎版本：`5.9.0-61469031+++UE5+Release-5.9`
- 网格 Actor 总数：`3229`（唯一静态网格 `266`，材质实例 `296`，材质槽 `1637`）
- 分区数量校验：`01_Terrain` 35、`02_Skyroot` 460、`03_TreeDistrict` 1694、`04_Abbey` 301、`05_Crops` 6、`06_SkyMarket` 132、`07_RiverTowns` 143、`08_MillRoad` 198、`09_SouthGate` 260，均与 `manifest.json` 一致
- 材质检查：`Total 296 tinted 82 unmatched set()`（含 6 个有植被分区的 `fol00–fol33` 共 96 个不透明材质实例），`Missing geometry [] Missing materials []`
- 场景 Rig：`CameraActor: 6`、`PlayerStart: 1`、`DirectionalLight: 1`、`SkyAtmosphere: 1`、`SkyLight: 1`、`VolumetricCloud: 1`、`ExponentialHeightFog: 1`，9 座钟楼锚点核对通过，`check.log` 以 `VERIFIED` 结束
- 注：`build_level.py` 无头导入期间 UE 5.9 日志出现过一条非致命的 Chaos `LogOutputDevice: Error: === Handled ensure`（与旧版一致），`rebuild.ps1` 会提示警告但全部 9 分区保存成功且独立重加载校验通过。
