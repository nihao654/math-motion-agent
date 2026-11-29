<div align="center">

<img src="文档/品牌/标记.png" alt="几何有象" width="96">

<h1>几何有象</h1>

<p><sub>GEOMETRY · MADE · VISIBLE</sub></p>

<h3>把想象，画为眼前模样</h3>

<p><b>一个 AI 数学助教</b>：老师课堂上现场演示，学生卡住就问它。</p>

<p><sub>15 类图型只是示例 · 不是能力边界</sub></p>

<p>
  <a href="https://nihao654.github.io/math-motion-agent/"><b>打开在线画廊 →</b></a>
</p>

<p>
  <a href="#快速开始">快速开始</a> ·
  <a href="#高阶几何看得见">高阶几何</a> ·
  <a href="#一条可信的流水线">流水线</a>
</p>

<p>
  <a href="https://github.com/nihao654/math-motion-agent/actions/workflows/tests.yml"><img src="https://img.shields.io/github/actions/workflow/status/nihao654/math-motion-agent/tests.yml?style=flat-square&label=tests" alt="tests"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/license-MIT-6c4df6?style=flat-square" alt="MIT">
</p>

</div>

一句话或一道题，AI 现场生成分步图解 + 可拖动的离线 HTML。**先算 → 再验 → 后画**；核验不过，不出图。

<table>
  <tr>
    <td align="center" width="25%"><h3>105.44°</h3><sub>Holonomy</sub></td>
    <td align="center" width="25%"><h3>5.7×10⁻¹⁴</h3><sub>解析 ↔ 数值</sub></td>
    <td align="center" width="25%"><h3>122</h3><sub>自动化测试</sub></td>
    <td align="center" width="25%"><h3>0</h3><sub>零依赖</sub></td>
  </tr>
</table>

<p align="center"><sub><b>01 · THE IDEA</b></sub></p>
<h2 align="center">这个项目是干什么的</h2>

一个 AI 数学助教，面向 **老师讲课** 和 **学生学习**。它不直接“生成一张看起来对的图”，也不是一个固定 15 张图的图库；它把抽象概念和证明步骤变成能看、能拖、能一步步对照的图，并且每张图都经过核验。15 类只是已经跑通的示例，新结构可以沿同一套流水线继续扩展。

| 你卡住的地方 | 它来帮你 | 你看到的 |
|---|---|---|
| 一句话 / 一道题<br>例：球面上平行移动一圈，向量为何会转？ | 讲解 · 计算 · 核验<br>分步推导，计算后再独立复核 | 分步图解 + 可拖动图<br>步骤与图形同步，离线 HTML |

> **不是固定图库。** 15 类只是示例；我们真正做的，是让 AI 按你的问题选图、生成图。新课程 = 新锦囊，新图型 = 一个适配函数或一份 JSON。

覆盖方向：**解析几何 · 微分几何 · 黎曼几何 · 几何拓扑**；基础层包含集合运算、幂集、笛卡尔积、关系图与德摩根等式。

> **关于“AI”**：当前发布版默认使用规则解析 + 本地确定性计算，不调用大模型。设计上，模型只负责“听懂问题”；计算、核验、渲染都不交给模型。模型接口已预留，但尚未接线。

<p align="center"><sub><b>02 · TWO AUDIENCES</b></sub></p>
<h2 align="center">两种人，两种用法</h2>

**老师 · 课堂上**

- 一句话现场出图，不用提前做课件
- 参数一拖，结论跟着变
- 证明讲到哪一步，图就演示到哪一步
- 现场验证学生的猜想；课后发一份 HTML 给学生复习

**学生 · 课上课后 · 科研时**

- 看不懂证明：步骤与图形同步
- 想象不出变换：连续变形看清过程
- 做题没把握：拖动参数验证
- 讨论班汇报：拖动验证公式

<p align="center"><sub><b>03 · GEOMETRY, MADE VISIBLE</b></sub></p>
<h2 align="center">高阶几何，看得见</h2>

对应解析几何、微分几何、黎曼几何、几何拓扑课程里最难想象的内容。当前发布版已核验的旗舰图：

**黎曼几何 · 平行移动与 Holonomy**

沿纬线平行移动一圈，向量回来时转了 **105.44°**：曲率变成看得见的方向差。  
`Holonomy = ∫ K dA = 2π(1 − cos θ)`；解析公式与 RK4 数值积分吻合到 `5.7×10⁻¹⁴`，单位长度、切向、K、A 均核验。

**微分几何 · 螺旋面 ↔ 悬链面**

拖动 t，曲面连续等距变形。`E = G = cosh²v`、`F = 0`、`H = 0` 在整个变形中不变，平均曲率恒为 0（极小曲面）；第一基本形式由有限差分复算。

**几何拓扑 · 曲面分类**

莫比乌斯带、环面、球面：展示 `χ = 2 − 2g`、亏格、可定向性；沿莫比乌斯带中线走一圈，法向量反向。χ、边界、法向量均核验。

<table>
  <tr>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_黎曼几何.webp" alt="黎曼几何" width="100%"><br>
      <sub><b>黎曼几何</b> · 平行移动与 holonomy</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_微分几何.webp" alt="微分几何" width="100%"><br>
      <sub><b>微分几何</b> · 螺旋面 ↔ 悬链面</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_拓扑曲面.webp" alt="拓扑曲面" width="100%"><br>
      <sub><b>拓扑曲面</b> · Möbius 带的单面单边</sub>
    </td>
  </tr>
  <tr>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_最速下降.webp" alt="最速下降" width="100%"><br>
      <sub><b>最速下降</b> · 锯齿路径与严格正交</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_特征向量.webp" alt="特征向量" width="100%"><br>
      <sub><b>特征向量</b> · 只拉伸、不转向</sub>
    </td>
    <td width="33%" align="center">
      <img src="docs/截图/画廊_集合可视化.webp" alt="集合可视化" width="100%"><br>
      <sub><b>集合可视化</b> · 维恩图与独立核验</sub>
    </td>
  </tr>
</table>

另外 9 类在[在线画廊](https://nihao654.github.io/math-motion-agent/)里，浏览器直接打开，不用安装任何东西。不在列表里的图，按[扩展一张新图](#扩展一张新图)的流程继续加。

<p align="center"><sub><b>04 · WHAT'S NEW</b></sub></p>
<h2 align="center">我们的创新点</h2>

1. **验证先行的渲染流水线** — 先算、先验、后画；渲染器只读取通过核验的数学量，核验不过不出图。
2. **解析 × 数值，双路互证** — 同一个量走两条路线：闭式公式对照 RK4 数值积分，Holonomy 吻合到 `5.7×10⁻¹⁴`。
3. **抽象概念“看得见”** — 联络 → 平行移动，曲率 → 回路转角，Gauss–Bonnet → 局部与整体。
4. **一门数学，一个“锦囊”** — 每个锦囊固定装六样东西；新增一门课 = 再做一个锦囊，主框架一行不用改。
5. **推导步骤与图形同步** — 螺旋面 → 悬链面的等距变形，每个推导步骤对应一帧 3D 变形。
6. **可信分级 + 诚实边界** — 已核验 / 数值核验 / 待复核 / 失败四档；不会就直说，绝不编造图形。
7. **15 类只是示例，不是上限** — 新课程 = 新锦囊，新图型 = 一个适配函数或一份 JSON；框架不重做。

<p align="center"><sub><b>05 · THE PIPELINE</b></sub></p>
<h2 align="center">一条可信的流水线</h2>

模型只负责“听懂”，算、验、画各自独立。

| 步骤 | 做什么 |
|---|---|
| 1 理解题意 | 自然语言 → 抽取参数 |
| 2 挑选锦囊 | 没有合适的就说“不会” |
| 3 精确计算 | 由程序精确计算 |
| 4 独立核验 | 另一条路线重算并对比 |
| 5 场景编译 | 统一 Scene JSON |
| 6 交互渲染 | 离线 HTML + 运行记录 |

> **三个分离**：理解和计算分离，计算和渲染分离，生成和核验分离。

<p align="center"><sub><b>06 · THE PLAYBOOK</b></sub></p>
<h2 align="center">“锦囊”是怎么运转的</h2>

每门数学一个锦囊，里面固定有六样东西：

| 六样东西 | 作用 |
|---|---|
| 什么时候找我 | 哪类问题交给它 |
| 需要你告诉我什么 | 缺了就追问 |
| 怎么交给画师 | 整理成统一“说明书” |
| 谁来复核 | 另一条路线重算，对不上不出图 |
| 谁来画图 | 只画通过复核的结果 |
| 哪些我不会 | 边界写明白，不会就直说 |

> **没有合适的锦囊？** 直接说“这个我还不会”，不乱画。

<p align="center"><sub><b>07 · IN MOTION</b></sub></p>
<h2 align="center">看看它动起来</h2>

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

<p align="center">
  <img src="文档/动图/最速下降_3D.gif" alt="最速下降：3D 曲面上的下降路径" width="100%">
  <br>
  <sub><b>3D 曲面</b> · 沿曲面下降</sub>
</p>

<p align="center">
  <img src="文档/动图/最速下降_2D.gif" alt="最速下降：等高线与正交折线" width="76%">
  <br>
  <sub><b>2D 俯视</b> · 等高线与正交折线</sub>
</p>

<p align="center"><sub>先看高度，再看方向：每一段都垂直于等高线，相邻两段严格正交。</sub></p>

<p align="center"><sub><b>08 · QUICK START</b></sub></p>
<h2 align="center">快速开始</h2>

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

<p align="center"><sub><b>09 · EXAMPLES</b></sub></p>
<h2 align="center">图型示例（当前 15 类）</h2>

下面 15 类是已经核验、可以直接打开的示例，不是能力上限。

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

<p align="center"><sub><b>10 · VERIFICATION</b></sub></p>
<h2 align="center">正确性保证</h2>

七道防线，任何一道不过都不出图：

1. **路由边界** — 关键词打分选技能；没有匹配就拒绝，不硬画
2. **参数 schema** — 只抽声明过的参数；越界夹取，失败回退并给出警告
3. **场景协议** — 检查场景类型、字段、范围、维度；不通过协议不进入渲染
4. **确定性内核** — 集合用 Python `set`，最优化用解析公式和数值算法，不靠模型心算
5. **独立核验器** — 不把场景里的 `expected` 当答案，重新算一遍；关键结论再用第二条数值路径交叉检查
6. **渲染器只读** — 渲染层只读已经核验的 Scene，不参与任何数学判断
7. **失败关闭** — 核验不过，不生成正式 HTML；只写运行记录，明确报错

结果分四档：<kbd>已核验</kbd> <kbd>数值核验</kbd> <kbd>待复核</kbd> <kbd>失败</kbd>。当前 122 个自动化测试全部通过。

**独立核验的边界**：它的独立，是指独立于模型的声明和渲染结果，不是两套完全不同的数学实现。关键地方会用解析公式对数值积分、解析梯度对中心差分、等值线求根对网格洪泛等第二条路径交叉检查。更严格的做法是把核验器用 SymPy 或独立实现重写，这是明确的改进方向。

<p align="center"><sub><b>11 · ARCHITECTURE</b></sub></p>
<h2 align="center">架构</h2>

```
一句话 / 一道题 / Scene JSON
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
单文件 HTML + 运行记录
```

15 类图型共用一套“场景 JSON → 视图模型 → 通用引擎”的流水线。**15 只是示例，不是上限**：新增一种图，只写适配函数或一份 JSON，不动引擎。

底层引擎是**看见变换（Math Motion）**；几何有象负责把课程问题接进这条流水线。

<p align="center"><sub><b>12 · EXTEND</b></sub></p>
<h2 align="center">扩展一张新图</h2>

```bat
:: 1. 先看要改哪些文件，输出一个紧凑上下文包
py 智能体架构\查文件.py "你的请求" --任务 加图型 --上下文

:: 2. 生成适配函数骨架
py 智能体架构\新建图型.py 你的图名 --维度 二维

:: 3. 迭代时跑快速测试，提交前跑全量
py 测试文件\运行测试.py --快
py 测试文件\运行测试.py
```

新增一门课 = 再做一个“锦囊”；15 类只是起点，你真正需要的那张图可以按这套流程继续加。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md) 与 [`图型编写指南.md`](图型编写指南.md)。欢迎提 Issue 和 PR，提交前请确保测试全绿。

<p align="center"><sub><b>13 · DESIGN</b></sub></p>
<h2 align="center">设计约定</h2>

15 张图共用一套角色配色，不按图型各自发挥：

- **平面 / 截切面** → 白色玻璃面
- **主数据** → 荧光蓝或青绿，一张图只选一个
- **次要方向 / 切向** → 浅蓝
- **强调 / 第二组** → 艳紫，面积不超过 15%
- **梯度 / 错误** → 红，只给这两类

完整规范见 [`智能体架构/设计系统_配色.md`](智能体架构/设计系统_配色.md)。

<p align="center"><sub><b>14 · LIMITS</b></sub></p>
<h2 align="center">已知边界</h2>

- 不是定理证明器；只保证技能声明范围内、关键结论可核验
- 只支持**有限集合**，区间与无限集合未完整支持；维恩图最多 3 个集合
- 自然语言解析是规则 + 表达式语法，不是任意语义理解
- 三维渲染用画家算法，不是光栅化，复杂曲面可能有遮挡顺序问题
- 模型通路已预留但未接线：设置 `.env` 里的 `LLM_API_KEY` 不会产生任何效果
- 空间解析几何的二次曲面（如单叶双曲面直母线）尚在扩展路线中，当前发布版未包含该示例
- 当前内置 15 类示例；任意新图型仍需增加适配函数或锦囊，尚不能对任意数学对象即时生成
- 当前发布版为 15 类图型、122 个自动化测试

<p align="center"><sub><b>15 · LICENSE</b></sub></p>
<h2 align="center">许可证</h2>

[MIT](LICENSE)
