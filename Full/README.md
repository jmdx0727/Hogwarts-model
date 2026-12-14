# Hogwarts 3D · 全城堡外景美术母版

2026-12-14 · Blender 4.5.3 LTS · 米制 · Z 向上 · 独立美术库 art

**继续制作推荐使用 [R16 阶道修正版](masters/Hogwarts_Full_ArtMaster_R16_Landing.blend)**，包含第二套 UV 与重新接合的船屋阶道。[修改前后](review/Landing.jpg) · [补拍白天全景](shots/Landing4K/plate_Day.png) · [阶道特写](shots/Landing4K/plate_StepsideN.png) · [转角特写](shots/Landing4K/plate_StairTurn.png)。这三张补拍为 3840 × 2160、16 位 PNG，Cycles CUDA 采样上限 32。其余正式图沿用下述完整 R16 批次，未将修正版冒充为所有原片的来源。

![精选画面](review/Highlights.jpg)

从 [R16 渲染母版](masters/Hogwarts_Full_ArtMaster_R16.blend) 开始，打开后在场景帧 180 使用 Proof.Day 查看全景。视口默认为实体模式。最终曝光请看 [全景总览](review/Exposures.jpg) 与下方原尺寸图。灯光、扫描石材与散射都在工程内，预览不需要联网。本轮没有改网页、发布游戏或安装包。

**状态**　已完成六个工作版本的制作、实拍检查及复拍。全城堡没有通过电影级美术验收。轮廓和主要位置沿用 R10，多个后翼、球场与自然环境仍需独立精修。请先读 [逐栋检查](review/Inventory.md)、[修改和遗留问题](review/ArtReview.md)、[影片和官方资料对照](review/Reference.md)。

## 实际画面

[五组 R10 与 R16 的固定相机对照](review/R10-R16.jpg) · [沿岸固定视角](review/Fixed-R16.jpg) · [架构与材质检查数据](review/Inventory.csv)

|原图|曝光帧|用途|
|---|---|---|
|[清晨](shots/Final/Dawn.png)|60|低位太阳和薄雾|
|[白天](shots/Final/plate_Day.png)|180|石墙、屋脊与船屋|
|[黄昏](shots/Final/Dusk.png)|300|逆侧光、窗灯及反射|
|[夜晚](shots/Final/Night.png)|420|月光与发光窗|
|[冬季](shots/Final/Winter.png)|540|坡面积雪、飘雪和低对比雾|
|[俯视](shots/Final/plate_High.png) · [湖面低机位](shots/Final/plate_Water.png)|180|庭院关系和湖岸轮廓|
|[背面](shots/Final/plate_Rear.png) · [左侧](shots/Final/plate_Left.png) · [右侧](shots/Final/plate_Right.png)|180|林缘、后翼、桥和山脊|

4K 原片为 3840 × 2160、16 位 RGB PNG。正式近景为 1920 × 1080、16 位 RGB PNG。[28 张近景原片](shots/Details) 分为 [礼堂至北翼](review/Details-1.jpg)、[图书馆至钟楼](review/Details-2.jpg)、[庭院与桥](review/Details-3.jpg)、[湖岸与外围](review/Details-4.jpg)。JPG 只用于查阅，未给原片加滤镜、锐化或超分辨率。未额外输出场景线性 EXR。

[正式渲染日志](logs/Final.log) 记录 RTX 4060 Laptop GPU、OptiX、时段、帧、采样与落盘。最终全景与近景分别采用自适应上限 32 和 20，工程内手动复渲默认上限 128。实际采样数以每个像素的自适应判断为准。使用 AgX、OpenImageDenoise、9 次总反弹上限、漫反射和光泽各 4、透射 6、体积 1。主光源外另有庭院及峡谷的大面积回光和厅内实际灯光。相机时间帧用于静帧状态。

## 可编辑文件

- [R16](masters/Hogwarts_Full_ArtMaster_R16.blend) 是首批十张全景和 28 张近景的来源。[R16 UV 工作副本](masters/Hogwarts_Full_ArtMaster_R16_UV.blend) 为后续材质修整增加 FabricMetric，原渲染 UV 仍在使用。该副本没有另行输出一套正式图。
- [建筑库](assets/Architecture.blend) 与 [增加第二套 UV 的建筑库](assets/Architecture_UV.blend) 二选一。用 Blender 的 Append 进入 Collection，按 Exterior - 区域名追加。完整拼合需带上 Site 和 Stone Details，共享的集合实例保持依赖。所有子库按城堡世界原点定位。单个区域不保证把所有相邻支承、原始饰件或实例带齐。
- [环境与植物](assets/Landscape.blend) 包含 Ground、Botany。[材质与世界](assets/Materials.blend) 从 Material 和 World 追加。[镜头与灯光](assets/Cameras.blend) 从 Collection、World 追加。独立库不携带母版场景曝光、时间线或色彩管理。优先用母版复现完整画面。
- 45 个文件图像已打包。源资产清单见 [环境贴图及旧库来源](assets/Phase2.csv)、[石材与屋面](../assets/素材授权.csv)、[扫描岩石](../assets/field/provenance.csv)。原始扫描与 HDR 来自 Poly Haven 的 CC0 素材。清单也包含此前取得但未使用的条目。具体加载项见 [母版图像表](logs/reopen.json)。影片与展览图片仅作参考，未取得对电影设计或原始图片的再授权。
- [读回和附件检查](logs/check.log) 在空工程中按库追加并复测时段。另见 [基础网格检查](logs/geometry.json)、[修正数据](logs/metric.json)、[UV 再读](logs/verify_uv.log)、[图像校验](logs/validation.json) 和 [Git 母版节点](logs/revisions.txt)。

## 重现步骤

建议在美术库的单独副本中执行。建模脚本会写同名阶段母版与日志。保留父目录中的 GreatHall_ArtMaster_R10.blend 和 source/study.py，已打包的成品母版可单独打开。下面是 PowerShell 命令，将 blender.exe 指向已安装的 4.5.3。从 Full 目录运行。

```powershell
$blender = 'blender.exe'
$env:FULL_GPU = 'CUDA'
$source = '../GreatHall_ArtMaster_R10.blend'
foreach ($i in 11..16) {
    & $blender -b $source --python-exit-code 1 -P src/roll.py -- "R$i" "Recheck$i" 1008 10 Lake Astro
    if ($LASTEXITCODE -ne 0) { throw "R$i failed" }
    $source = "masters/Hogwarts_Full_ArtMaster_R$i.blend"
}
$env:FULL_GPU = 'OPTIX'
& $blender -b $source --python-exit-code 1 -P src/roll.py -- read Final 3840 32 Day High Water Rear Left Right Dawn Dusk Night Winter *> logs/Final.log
```

脚本主动核对 4060 设备。换 GPU 时须改 roll.py 的选择条件。Final 批次会继续生成 Details，重跑前请保留原始文件。每个镜头由 cameras.json 中的矩阵、焦距与帧记录。旧版清单没有 frame 字段时使用 180。first11 到 first16 是 A 轮生成脚本，second16、third16 为 B、C 轮，R16 为 D 轮。masters 下 Trial 与 Second、Third 为相应修正前版本。原版和修正版都已提交，恢复时先另存。

从母版执行 src/publish.py 写资产库，src/geometry_check.py 生成几何检查，src/refine_uv.py 产出附加 UV 副本，再对该副本运行 src/verify_uv.py。检查脚本 src/checks.py 在空白 Blender 后台进程运行。src/gallery.py 与 src/verify_delivery.py 使用普通 Python、Pillow 和 NumPy，从已存在的试片、最终原片及日志生成对照页与校验结果。中断记录 slow_audit、节点参数错误 node_error 及发布时缺少导入的日志已保留，后续成功结果见 B15、A14 与 verify_uv。未过滤的 survey_unfiltered.json 是历史排错数据，正式清单使用 survey.json。

## 阶道补拍与恢复

修正工程已经组装好。若只取补件，可以使用 [LandingCorrection.blend](assets/LandingCorrection.blend)，先隐藏 [清单](assets/replace.json) 中的四个旧对象，再追加 Replacement - boat landing。补件包含新楼梯和两个局部裁过的岩块，已在空白工程重载。若同时使用旧岸岩会再次遮挡阶道。

在副本内，完成 UV 版后可复现该次局部修改。首轮截面参数的报错保留在 logs/landing_section_error.log，成功记录在 logs/Landing.log 和 logs/Landing4K.log。

```powershell
$env:FULL_GPU = 'CUDA'
& $blender -b masters/Hogwarts_Full_ArtMaster_R16_UV.blend --python-exit-code 1 -P src/roll.py -- R16_Landing Landing 1280 14 StepsideN StairPlan StairTurn Day
& $blender -b masters/Hogwarts_Full_ArtMaster_R16_Landing.blend --python-exit-code 1 -P src/roll.py -- read Landing4K 3840 32 StepsideN StairTurn Day *> logs/Landing4K.log
& $blender -b masters/Hogwarts_Full_ArtMaster_R16_Landing.blend --python-exit-code 1 -P src/landing_library.py
```

美术库 Git 分支为 art，保护分支 backup/R10-before-full 指向 12cf347。R11 至 R16 母版提交分别为 501f0e0、af09e0f、5ab5f8d、b132ab0、c128a9d、407f234，附加 UV 副本是 fae346b，阶道修正及首批正式图为 0512b57。母版、脚本、检查结果和原片都保存在独立美术库 Full。公开照片的查阅缓存留在工作区临时目录，不随美术库分发。

