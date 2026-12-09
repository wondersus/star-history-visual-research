# Star History 的视觉实现研究

**核查日期 2026 年 12 月 9 日（UTC+8）**

**样本 `rohitg00/ai-engineering-from-scratch` 的仓库详情页及其公开分享资产**

Star History 把表现性集中在可以单独分享的图形上。搜索、导航和标签页采用克制的网页排版。项目名、数据、雷达图和排名章集中在一张横版海报里，折线图另占一个阅读区。折线图在 SVG 渲染时做像素位移，雷达图在生成路径时改变采样点，两者都留下手绘笔触。品牌识别来自字形、笔触和层次，导出文件可以带着这些特征离开网页。 [线上详情页](https://www.star-history.com/rohitg00/ai-engineering-from-scratch/) · [项目对 xkcd 画风的说明](https://www.star-history.com/blog/introducing-the-new-star-history-com/)

## 交互网页 Demo

[打开 TRAE 线上 Demo](https://37oqazc6cfncpf3ydpv.traesite.cn/)

[手绘笔触工作台源码](demo/index.html) 是一份自包含的 HTML 文件，可以直接在浏览器打开。折线可调位移、频率、线宽和种子，雷达可调偏移、取样间距、线宽和填色，徽章可调花瓣、花边、颗粒和高光。每种图形都可以叠加原始轮廓。

## 1. 版式、字体和用色

| 层次 | 实测样本 | 视觉作用 |
| --- | --- | --- |
| 网页界面 | Figtree，`#fafafa` 底色，`#363636` 顶栏，浅灰选中标签 | 搜索和导航保持连续、易扫读的层次 |
| 仓库海报 | 白底、细边框。左列由创建日期、作者、仓库名、头像和指标组成，右列放雷达图 | 视线先落在仓库名和标星数字，再读指标形状 |
| 图表 | xkcd 字体。雷达图用 `#16a34a`，浅色折线样例用 `#dd4528` | 绿色面积承载多指标概况，橙红轮廓突出时间趋势 |
| 排名章与署名 | 右上角金色章，右下角小尺寸站点署名 | 排名形成局部高对比，署名随独立图像保留 |

线上浏览器的样本视口宽 885 CSS px，海报外框约 853 × 448 CSS px，接近 1200 × 630 的原始比例。公开实现有一套固定尺寸的 Flexbox 布局，网页用 `ResizeObserver` 读取容器宽度后等比缩放。头像、仓库名和数据的相对位置因此可以在网页与横版社交预览之间延续。 [线上详情页](https://www.star-history.com/rohitg00/ai-engineering-from-scratch/) · [公开海报模板](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/card-landscape1.tsx#L105-L138) · [网页缩放逻辑](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/frontend/pages/%5B...slug%5D.tsx#L144-L176)

## 2. 三种图形的实现

![同一组合成数据点的三组笔触对照。左侧是原始折线，中间应用 SVG 位移滤镜，右侧对路径中间点做法向扰动。三列下半部放大了相同的一段。](figures/stroke-study.png)

对照图使用同一组五个控点、同样的笔宽和同样的局部放大范围。空心圆标出原始坐标。移除中间列的滤镜会改变渲染结果。右列的扰动路径逐一经过原始控点。 [对照图 SVG](figures/stroke-study.svg) · [生成脚本](figures/build_stroke_study.py)

### 折线图在渲染时做位移

1. D3 将日期与标星量映射到坐标，使用 `curveMonotoneX` 连接数据点。日期按升序排列时，插值保持相邻数据点之间的升降关系，为描边提供平滑路径。
2. 线上 SVG 的 `xkcdify` 滤镜用 `feTurbulence` 生成分形噪声，`baseFrequency` 为 `0.05`。接着 `feDisplacementMap` 用 R 通道控制 X 向位移，G 通道控制 Y 向位移，`scale` 为 `5`。按 SVG 的计算规则，每个方向的名义采样偏移约在 ±2.5 用户单位以内。
3. 数据线、坐标轴主线和图例框的轮廓使用这个滤镜。刻度与图例文字主要靠 xkcd 字形形成手写感。悬停仍用图上的数据点坐标。实际 SVG 的滤镜采用 `userSpaceOnUse`，因此比较笔触时需要同时记录滤镜参数和图形尺寸。

公开代码和实测 SVG 中的两项滤镜参数一致。手描边缘和数据映射处于不同的渲染阶段，调整笔触时可以保持刻度和数据值稳定。 [折线图源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/xy-chart.tsx#L249-L280) · [笔触滤镜源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/utils/addFilter.tsx#L3-L15) · [坐标轴源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/utils/drawAxis.tsx) · [图例源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/utils/drawLegend.tsx) · [D3 插值说明](https://d3js.org/d3-shape/curve#curveMonotoneX) · [SVG 位移规则](https://developer.mozilla.org/en-US/docs/Web/SVG/Reference/Element/feDisplacementMap)

### 雷达图在路径生成时扰动

线上样本使用五个方向，分别表示 Stars、Contributors、New Stars、New Pushes 和 Forks。各指标的相对位置映射成半径，左列保留原始数量。雷达图绘制浅灰虚线网格、绿色数据边和 15% 不透明度的绿色填充。线上图形以 `400 × 400` 的 SVG 嵌入卡片，数据圆点以白色描边与绿色区域分开。 [线上详情页](https://www.star-history.com/rohitg00/ai-engineering-from-scratch/)

路径算法先把每条边分段，再使用固定种子的随机序列沿边的法线偏移。偏移幅度乘以 `sin(πt)`，其中 `t` 是当前采样点在一条边上的相对位置。首尾两端的偏移归零，边缘可以起伏，顶点仍能精确对应数据。网页把可交互的 SVG 热区叠放在静态雷达图的同一坐标系中。公开参考代码使用六轴配置，可以在其中核对同一套分段与扰动方法。 [雷达几何算法](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/radar-svg.ts#L21-L93) · [公开版交互层](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/frontend/pages/%5B...slug%5D.tsx#L374-L396) · [实测前端构建](https://www.star-history.com/assets/index-TzqbCOBB.js)

### 排名章用矢量图层模拟烫金

- **轮廓。** 沿圆周用二次贝塞尔曲线生成花瓣。不同频率的正弦波叠加到半径上，带来轻微的不规则感。
- **光泽。** 外圈与内盘分别用径向渐变着色。窄条斜向高光由剪裁路径限制在章面内。深色和浅色同心虚线错位，形成冲压边缘的观感。
- **表面。** 章面叠上低透明度的高频噪声，外围另加轻微模糊、偏移的阴影。这里的噪声用于表现材料颗粒。
- **文字。** 排名号、标签和日期分别排版。浅色字层微微向右下偏移，深色字层置于原位，两层形成压印的明暗边缘，可以随排名和日期动态更新。

右上角圆形排名章使用这套图层。README 的长条徽章保留金属色面的视觉语言，采用另一套适合小尺寸展示的矢量结构。 [圆章轮廓源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/card-landscape1.tsx#L21-L45) · [材质与压印文字源码](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/shared/packages/card-landscape1.tsx#L146-L220) · [README 排名徽章实物](https://api.star-history.com/badge?repo=rohitg00%2Fai-engineering-from-scratch&type=rank)

## 3. 同一视觉语言如何进入不同输出

以下均为同一公开仓库样本的 HTTP 200 响应。尺寸取自 SVG 属性或 PNG 文件头，文件大小取自解码后的响应体。

| 输出 | 实测格式与尺寸 | 保留画风的方式 |
| --- | --- | --- |
| [浅色趋势图](https://api.star-history.com/chart?repos=rohitg00%2Fai-engineering-from-scratch&type=date) | SVG，800 × 533.333 | 内嵌 xkcd WOFF 和两张 PNG 图像，保留位移滤镜与 `#dd4528` 曲线 |
| [深色趋势图](https://api.star-history.com/chart?repos=rohitg00%2Fai-engineering-from-scratch&type=date&theme=dark) | SVG，800 × 533.333 | 同一滤镜换用 `#0d1117` 底色和 `#ff6b6b` 曲线 |
| [排名徽章](https://api.star-history.com/badge?repo=rohitg00%2Fai-engineering-from-scratch&type=rank) / [趋势徽章](https://api.star-history.com/badge?repo=rohitg00%2Fai-engineering-from-scratch&type=trending) | SVG，216 × 64 / 266 × 64 | 四组渐变处理卡面、高光、金属与丝带。样本的字形已转成路径，独立显示时无需额外加载字体 |
| [仓库社交预览](https://api.star-history.com/og?repos=rohitg00%2Fai-engineering-from-scratch) | PNG，1200 × 630 | 详情页通过 `og:image` 引用这张图，分享客户端直接显示整张排版 |

内嵌字体的收益和成本都可以测量。浅色趋势图文件为 **67,069 字节**，其中 WOFF 的 Base64 字符串占 **53,408 字节，约 79.6%**。图在嵌入环境和独立打开时都能取得相同字形与图像，同时需要携带这些数据。README 的浅色与深色资源由 `<picture>` 按查看者的配色偏好选择。设计和缓存也相互影响，实测图片响应声明了 24 小时缓存。 [浅色 SVG 文件](https://api.star-history.com/chart?repos=rohitg00%2Fai-engineering-from-scratch&type=date) · [README 嵌入说明](https://www.star-history.com/blog/how-to-use-github-star-history/#how-to-embed-the-chart-in-your-readme)

公开的参考实现还提供了两条可追踪的导出链路。趋势图的浏览器导出先克隆 SVG，剥离提示点和浏览器专用元素，内嵌图像后交给 Canvas 光栅化。横版仓库卡通过一个布局模板供 React 与服务端 Satori 使用。该版本的 Satori 函数生成 SVG。线上样本的 `/og` 最终返回 PNG。 [折线 PNG 导出](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/frontend/components/StarChartViewer.tsx#L174-L235) · [公开 Satori 实现](https://github.com/star-history/star-history/blob/8f5608175d95aa224c656e8b4efa55ed094b889f/backend/og-card.ts#L38-L58)

## 4. 复核方法与范围

- **线上页面。** 检查详情页实际渲染的 CSS 字体、底色、尺寸和 SVG 节点。解码雷达图的 Data URL，核对网格、色值、填色透明度和轮廓。线上部署的五轴与所读公开源码的六轴配置均已区分。 [仓库详情页](https://www.star-history.com/rohitg00/ai-engineering-from-scratch/)
- **输出样本。** 解析上表链接的公开响应，核对媒体类型、尺寸、滤镜、内嵌资源与缓存头。尺寸和文件大小记录的是该仓库在核查日的样本，其他仓库、主题和更新时间会改变响应。
- **源码。** GitHub 引用固定在提交 `8f5608175d95aa224c656e8b4efa55ed094b889f`，用来解释可对应的绘图与导出方法。线上交付格式以实际响应为准。 [参考提交](https://github.com/star-history/star-history/commit/8f5608175d95aa224c656e8b4efa55ed094b889f)
- **绘图实验。** 在仓库根目录运行 `python3 figures/build_stroke_study.py` 可重新生成对照 SVG，仅用 Python 标准库。仓库内的 PNG 是该 SVG 的 1.5 倍光栅版本。图使用合成轨迹、独立配色以及等尺度取样，便于检查两种扰动对同一条路径的影响。 [SVG 源文件](figures/stroke-study.svg) · [生成脚本](figures/build_stroke_study.py)
