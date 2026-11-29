<div align="center">

<img src="文档/品牌/标记.png" alt="看见变换" width="96">

<h1>看见变换</h1>

<p><sub>MATH MOTION</sub></p>

<h3>把数学结构编译成可交互的演示页</h3>

<p>
  <a href="https://nihao654.github.io/math-motion-agent/"><b>打开在线画廊 →</b></a>
</p>

<p>
  <a href="#快速开始">快速开始</a> ·
  <a href="#图型一览">图型一览</a> ·
  <a href="#设计约定">设计约定</a>
</p>

<p>
  <a href="https://github.com/nihao654/math-motion-agent/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/nihao654/math-motion-agent/tests.yml?style=flat-square&label=tests" alt="tests"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/license-MIT-6c4df6?style=flat-square" alt="MIT">
</p>

</div>

一句话或一份 Scene JSON，得到一张能拖拽、能播放、能逐帧看的数学演示页。全程离线，零第三方依赖，不调用任何大模型。

## 这是什么

一条本地编译管线。每一步都能单独停下来检查：

- **15 类图型** — 覆盖数学系本科六门核心课，以及集合论、最优化、拓扑与黎曼几何
- **可审计** — 每张图的数值由独立核验器从 Scene JSON 重算一遍，核验不通过就不出正式页面
- **零依赖** — Python 3.10+，不装任何第三方库；产出的 HTML 单文件、内联 CSS/JS、可离线双击打开
- **不调用大模型** — 不需要 API Key，没有 token 成本，数学结果不会因模型波动而改变

## 看看它长什么样

<table>
  <tr>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_最速下降.webp" alt="最速下降" width="100%"><br>
      <sub><b>最速下降</b> · 锯齿路径与严格正交</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_黎曼几何.webp" alt="黎曼几何" width="100%"><br>
      <sub><b>黎曼几何</b> · 平行移动与 holonomy</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_导数切线.webp" alt="导数切线" width="100%"><br>
      <sub><b>导数切线</b> · 割线趋于切线</sub>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_特征向量.webp" alt="特征向量" width="100%"><br>
      <sub><b>特征向量</b> · 只拉伸、不转向</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_拓扑曲面.webp" alt="拓扑曲面" width="100%"><br>
      <sub><b>拓扑曲面</b> · Möbius 带的单面单边</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_集合可视化.webp" alt="集合可视化" width="100%"><br>
      <sub><b>集合可视化</b> · 维恩图与独立核验</sub>
    </td>
  </tr>
</table>

另外 9 类在[在线画廊](https://nihao654.github.io/math-motion-agent/)里，浏览器直接打开，不用安装任何东西。

## 看看它动起来

截屏看不出差别，这四帧是同一张图的四个瞬间。

<table>
  <tr>
    <td width="25%" align="center">
      <img src="文档/故事板/特征向量_t0.png" alt="t = 0.00：单位圆" width="100%"><br>
      <sub>t = 0.00</sub>
    </td>
    <td width="25%" align="center">
      <img src="文档/故事板/特征向量_t33.png" alt="t = 0.33：圆开始拉伸" width="100%"><br>
      <sub>t = 0.33</sub>
    </td>
    <td width="25%" align="center">
      <img src="文档/故事板/特征向量_t66.png" alt="t = 0.67：椭圆成形" width="100%"><br>
      <sub>t = 0.67</sub>
    </td>
    <td width="25%" align="center">
      <img src="文档/故事板/特征向量_t100.png" alt="t = 1.00：最终椭圆" width="100%"><br>
      <sub>t = 1.00</sub>
    </td>
  </tr>
</table>

单位圆在 M(t) 下变成椭圆；两个特征方向只拉伸、不转向。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="文档/动图/最速下降_3D.gif" alt="最速下降：3D 曲面上的下降路径" width="100%"><br>
      <sub><b>3D 曲面</b> · 沿曲面下降</sub>
    </td>
    <td width="50%" align="center">
      <img src="文档/动图/最速下降_2D.gif" alt="最速下降：等高线与正交折线" width="100%"><br>
      <sub><b>2D 俯视</b> · 等高线与正交折线</sub>
    </td>
  </tr>
</table>

同一组迭代：左边看高度，右边看方向；每一段都垂直于等高线，相邻两段严格正交。

## 快速开始

环境：**Python 3.10+**，不需要安装任何第三方库。

```bash
git clone https://github.com/nihao654/math-motion-agent.git
cd math-motion-agent
```

**Windows**

```bat
:: 生成一张集合维恩图
py 智能体架构\运行智能体.py "A={1,2,3}, B={2,3,4}，求 A∩B"

:: 跑全部测试
py 测试文件\运行测试.py
```

**macOS / Linux**

```bash
# 生成一张集合维恩图
python3 智能体架构/运行智能体.py "A={1,2,3}, B={2,3,4}，求 A∩B"

# 跑全部测试
python3 测试文件/运行测试.py
```

产物写在 `输出/` 下，双击 HTML 即可离线打开。

## 图型一览

| 课程 | 图型 |
|---|---|
| 数学分析 | 导数切线 · 水平集 |
| 高等代数 | 线性变换 · 特征向量 |
| 常微分方程 | 向量场 |
| 复变函数 | 保角映射 |
| 概率统计 | 中心极限定理 |
| 近世代数 | Burnside 引理 |
| 最优化 | 最速下降 · 牛顿法 · FONC |
| 集合论 | 集合可视化 |
| 微分几何 · 拓扑 · 黎曼几何 | 等距曲面族 · 拓扑曲面 · 平行移动 |

## 正确性保证

七道防线，任何一道不过都不出图：

1. **场景协议** — 字段类型、范围、维度不合法，渲染前就拒绝
2. **Python 精确计算** — 集合运算、矩阵运算、数值积分都在 Python 里算，不交给渲染层
3. **独立核验器** — 从 Scene JSON 重新算一遍结果再对比，不复用编译阶段的值
4. **渲染器只读数据** — 渲染层不参与任何数学判断
5. **失败不出图** — 核验不通过，不生成正式 HTML
6. **状态分级** — 已核验 / 数值核验 / 待人工复核 / 失败
7. **可追溯** — 每次运行写 `运行记录.json`，能定位到哪一步出的问题

## 架构

```
一句话 / Scene JSON
        │
        ▼
数学语义 + 参数校验
        │
        ▼
独立核验（重算一遍）
        │
        ▼
视图模型（图元列表）
        │
        ▼
通用 Canvas 引擎
        │
        ▼
单文件 HTML
```

新增一种图，只写适配函数或一份 JSON，不动引擎。

## 扩展一张新图

```bat
:: 1. 先看要改哪些文件，输出一个紧凑上下文包
py 智能体架构\查文件.py "你的请求" --任务 加图型 --上下文

:: 2. 生成适配函数骨架
py 智能体架构\新建图型.py 你的图名 --维度 二维

:: 3. 迭代时跑快速测试，提交前跑全量
py 测试文件\运行测试.py --快
py 测试文件\运行测试.py
```

详见 [`CONTRIBUTING.md`](CONTRIBUTING.md) 与 [`图型编写指南.md`](图型编写指南.md)。欢迎提 Issue 和 PR，提交前请确保测试全绿。

## 设计约定

15 张图共用一套角色配色，不按图型各自发挥：

- **平面 / 截切面** → 白色玻璃面
- **主数据** → 荧光蓝或青绿，一张图只选一个
- **次要方向 / 切向** → 浅蓝
- **强调 / 第二组** → 艳紫，面积不超过 15%
- **梯度 / 错误** → 红，只给这两类

完整规范见 [`智能体架构/设计系统_配色.md`](智能体架构/设计系统_配色.md)。

## 已知边界

- 只支持**有限集合**，区间与无限集合未完整支持
- 维恩图最多 3 个集合
- 自然语言解析是规则 + 表达式语法，不是任意语义理解
- 三维渲染用画家算法，不是光栅化，复杂曲面可能有遮挡顺序问题
- 模型通路已预留但未接线：设置 `.env` 里的 `LLM_API_KEY` 不会产生任何效果
- 不宣称能证明任意数学命题

## 许可证

[MIT](LICENSE)
