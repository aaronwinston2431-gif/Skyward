# 天穹回响  ·  Skyward

**圣骑士举剑，光柱自天而降**　·　10.000 秒　·　24 fps　·　1280 × 720　·　五镜　·　无声

![光柱触剑前后的第三镜](08_preview/S03/S03_0073_0109_0144.png)

[播放成片](07_output/Skyward.mp4)　·　[分镜](shotlist.csv)　·　[参数和节点](02_assets/Controls.md)　·　[合同附件与使用范围](02_assets/Rights.md)

## 打开与检查

完整下载当前版本并解压。保留八个目录的相对位置。使用 **Blender 4.5.18 LTS**，可关闭自动执行脚本并离线打开。只看动作时可用实体视图预览。特效亮度、金属、云气和辉光以 Cycles 的 F12 渲染为准。

1. 在 [主工程](01_project/Skyward.blend) 切至相机视图。第 96 帧骑士双手举稳剑。第 97 帧云隙出现，第 103 帧光束正在下降，第 109 帧在剑尖闪光。保持同一个侧面机位看至第 123 帧，脚下才开始响应。
2. 在大纲视图找到 `CTRL.Skill`，在对象属性的自定义属性中改 `trigger`。改为 103 后，空中、剑尖、地面三个时点应为 103、115、129。回到 97 再把 `particles` 改为 0，跳至第 150 帧，可见碎光消失、主束保留。请在副本上修改。
3. [剪辑工程](05_edit/Assembly.blend) 用五条可编辑的图像序列直切。片头到片尾共 240 张 [逐帧图](04_render)，全部使用 16 位 RGB PNG，按原时间轴连续编号。图像已应用 AgX，剪辑用 Standard 和 sRGB，避免重复变换。

## 工程参数

| 部分 | 本版设置 |
|---|---|
| 主场景 | SKYWARD | 天穹回响，米制，比例 1，帧 1 至 240 |
| 光照 | Cycles CPU，最多 12 次采样，自适应下限 4，阈值 0.07，降噪 OPENIMAGEDENOISE |
| 色彩 | sRGB，AgX，AgX - Medium High Contrast，曝光 0.0，Gamma 1.0 |
| 工程结构 | 147 个对象、19 根角色骨、74 个材质、13 组几何节点、5 台绑定相机 |
| 主工程输出 | `//../04_render/`。原生批渲时建议改为新目录。下方分镜渲染工具固定另存 |
| 交付视频 | H.264 High，BT.709，YUV 4:2:0，逐行，恒定 24 fps，静音。依照剪辑工程的顺序直接编码 16 位源图 |
| 预览 | [每镜首中尾、低码率片段和四画面对照](08_preview/README.md) |

## 可选的离线复验

打开两个工程都无需运行脚本。下列命令在本说明所在目录执行，`blender` 指向 Blender 4.5.18 LTS 的可执行文件。脚本以纯文本交付，可先检查内容。首条核验清单、双手握点、光束顺序、开关和剪辑链接。第二条在新建的 `rerender` 目录中重渲每镜一帧。

```text
blender -b --factory-startup --disable-autoexec --offline-mode --python-exit-code 19 -P 01_project/verify.py
blender -b --factory-startup --disable-autoexec --offline-mode 01_project/Skyward.blend --python-exit-code 19 -P 01_project/render_shots.py -- proof
```

想检查接触过程，可把末尾的 `proof` 改为 `96,97,103,109,123`。改为 `all` 会渲染 240 帧。每次运行前请将上一份 `rerender` 移至别处，脚本会拒绝覆盖已有目录。独立重新渲染时，硬件、线程、色彩管理与降噪版本可能引入细微数值差异。

[资源清单](02_assets/BOM.csv) · [对象表](02_assets/objects.csv) · [节点表](02_assets/effects.csv) · [动作采样](03_cache/events.csv) · [文件校验](manifest.json)
