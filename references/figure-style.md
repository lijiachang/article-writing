# 配图规范

文章配图统一用手绘风格的 PNG 位图:先写 SVG 源文件,再渲染成 PNG,文章里引用 PNG。

## 文件

- 源文件 `images/<名字>.svg`,渲染结果 `images/<名字>.png`,两个都保留。
- 文章里引用 PNG:`![图题](images/<名字>.png)`。
- 渲染:`scripts/svg2png.sh images/<名字>.svg`,输出同名 PNG(2 倍分辨率,画布大小取自 `viewBox`)。
- 风格参考:[../assets/figure-example.svg](../assets/figure-example.svg),渲染结果是同名 PNG。
- 手写字体 `Hannotate SC`、`Chalkboard SE` 是 macOS 自带的;在其他系统上渲染时,装一款中文手写字体并加到 `font-family` 最前面。

## 画法

手绘效果由两样东西组成:图形经过一个抖动滤镜,文字用手写字体。不依赖第三方库。

SVG 的开头固定用下面这段,只改 `viewBox` 的宽高(`width`、`height` 和它保持一致):

```svg
<svg viewBox="0 0 820 400" width="820" height="400" xmlns="http://www.w3.org/2000/svg" font-family="'Hannotate SC','Chalkboard SE',sans-serif">
  <rect width="820" height="400" fill="#ffffff"/>
  <defs>
    <filter id="wob" x="-5%" y="-10%" width="110%" height="120%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>
    <pattern id="hb" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)"><line x1="0" y1="0" x2="0" y2="7" stroke="#b5d3f1" stroke-width="2.2"/></pattern>
    <pattern id="hr" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)"><line x1="0" y1="0" x2="0" y2="7" stroke="#efc3c1" stroke-width="2.2"/></pattern>
    <pattern id="hg" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)"><line x1="0" y1="0" x2="0" y2="7" stroke="#bcdfbe" stroke-width="2.2"/></pattern>
  </defs>
```

**图形**:

- 所有图形(矩形、线、箭头、弧)放进同一个 `<g filter="url(#wob)" fill="none" stroke-linecap="round" stroke-linejoin="round">`。必须是同一个组:单独给一条水平或竖直的线加滤镜,它的包围盒宽或高为 0,滤镜不生效。
- 轮廓线 `#333`,线宽 1.8;箭头线宽 2.2;次要的虚线 `#999`,线宽 1.6,`stroke-dasharray="7,6"`。
- 箭头不用 `marker`,直接画成路径:一条线加箭头处的两条短线(长约 11,和主线夹角约 0.5 弧度)。
- 需要强调的区域用斜线填充,不用纯色:蓝 `url(#hb)`、红 `url(#hr)`、绿 `url(#hg)`。普通区域不填充。矩形的填充比边框各缩进 3 px,单独画一个不带描边的矩形。

**文字**:

- 文字放在滤镜组外面,不加抖动。
- 标题 22 px 加粗 `#222`,副标题 14 px `#666`;关键标注(变量名和取值)17 px 加粗并用对应的颜色;说明文字 13–14 px `#666`;斜线填充上的文字 15–16 px 加粗 `#111`。
- 箭头起点离上方文字的基线至少 10 px。

**颜色含义**:

红 `#b23b37` 表示问题或写入方,绿 `#2e7d32` 表示方案或读取方,蓝 `#4a90d9` 表示数据,灰 `#666` / `#999` 表示说明和次要线条。背景为白色。

## 检查

渲染后把 PNG 交给子代理看,检查文字重叠、出界、箭头指向和填充上的文字能否读清,有问题改 SVG 后重新渲染。
