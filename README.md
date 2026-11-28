<div align="center">
  <img src="文档/横幅.svg" alt="看见变换智能体 · Math Motion" width="100%">
  <br><br>
  <a href="https://nihao654.github.io/math-motion-agent/"><img src="https://img.shields.io/badge/Live_Demo-GitHub_Pages-22D3EE?style=for-the-badge&logo=github&logoColor=white" alt="在线试玩"></a>
  <a href="#30-秒上手"><img src="https://img.shields.io/badge/Quick_Start-Local-34D399?style=for-the-badge&logo=terminal&logoColor=white" alt="快速开始"></a>
  <br><br>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Tests-159_passed-22D3EE?style=flat-square" alt="159 项测试通过">
  <img src="https://img.shields.io/badge/Dependencies-0-34D399?style=flat-square" alt="零第三方依赖">
  <img src="https://img.shields.io/badge/API_Cost-%C2%A50-8B5CF6?style=flat-square" alt="零 API 成本">
  <img src="https://img.shields.io/badge/License-MIT-FBBF24?style=flat-square" alt="MIT License">
  <a href="https://github.com/nihao654/math-motion-agent/actions/workflows/tests.yml"><img src="https://github.com/nihao654/math-motion-agent/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <br><br>
  <b>把数学结构编译成可交互的 HTML。</b><br>
  <sub>15 类图型 · 159 项测试 · 全离线 · 零第三方依赖 · 每张图都由独立核验器复算</sub>
</div>

---

**看见变换智能体（Math Motion）** 是一个本地数学可视化智能体。它不是“画图脚本合集”，而是一条可审计的编译管线：

> **一句话 / Scene JSON → 数学语义 → 独立核验 → 图元列表 → 通用 Canvas 引擎 → 单文件 HTML**

输入一句话，得到一张能拖拽、能播放、能逐帧看的数学演示页；全程离线、零第三方依赖、零 API 成本。

## 一屏看懂

<table>
  <tr>
    <td width="50%" align="center">
      <img src="文档/截图/黎曼几何.webp" alt="黎曼几何：平行移动与 holonomy" width="100%"><br>
      <sub><b>黎曼几何</b> · 纬线上的平行移动与 holonomy</sub>
    </td>
    <td width="50%" align="center">
      <img src="文档/截图/最速下降.webp" alt="最速下降：3D 曲面与等高线锯齿" width="100%"><br>
      <sub><b>最速下降</b> · 3D 抛物面 + 2D 等高线投影</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="文档/截图/集合交集.webp" alt="集合论：三集合维恩图" width="100%"><br>
      <sub><b>集合论</b> · 三集合维恩图与独立核验</sub>
    </td>
    <td width="50%" align="center">
      <img src="文档/截图/拓扑曲面.webp" alt="拓扑曲面：Möbius 带" width="100%"><br>
      <sub><b>拓扑曲面</b> · Möbius 带的单面、单边与法向量翻转</sub>
    </td>
  </tr>
</table>

## 这是什么

- **一句话到一张图**：路由、参数抽取、场景编译、核验、渲染全部在本地完成，结果可复现。
- **15 类图型**：覆盖数学分析、高等代数、常微分方程、复变函数、概率统计、近世代数，以及集合论、最优化、微分几何、拓扑与黎曼几何。
- **可审计**：每张图的数学结果都由独立核验器从 Scene JSON 重新计算；核验不通过，不生成正式页面。
- **零依赖**：Python 3.10+，不需要 `pip install`；生成的 HTML 是单文件、内联 CSS/JS、可离线双击打开。
- **不调用大模型**：不需要 API Key，没有 token 成本，也不会因为模型波动改变数学结果。

| | 常见画图脚本 | 看见变换智能体 |
|---|---|---|
| 输入 | 手写参数 | 一句话 / 场景 JSON |
| 数学计算 | 散落在渲染代码里 | Python 精确计算 + 独立核验 |
| 输出 | 依赖 Matplotlib / Plotly | 单文件 HTML，零依赖、可离线 |
| 失败行为 | 画错也照样出图 | 核验失败拒绝出图 |
| 扩展方式 | 再写一个脚本 | 加一个适配器，或只写 JSON |

## 在线演示

浏览器直接打开，不需要安装任何东西：

**▶ [打开在线画廊](https://nihao654.github.io/math-motion-agent/)**

| 演示 | 看什么 |
|---|---|
| 最速下降 | 等高线上的锯齿路径、精确线搜索、相邻两段严格正交 |
| 水平集 | 曲面被水平面切片、截线投影、C 变化时两条曲线分与合 |
| 牛顿法 | 牛顿方向 `−Q⁻¹g` 与最速下降方向 `−g` 的对比 |
| 拓扑曲面 | Möbius 带、Klein 瓶、环面、球面的拖拽与参数动画 |
| 黎曼几何 | 球面纬线上的平行移动与 holonomy |
| 集合论 | 维恩图、幂集 Hasse 图、笛卡尔积、关系图 |

> 在线页面与本地生成的 HTML 使用同一套渲染引擎；所有演示均为单文件、零外部依赖。

## 30 秒上手

环境：**Python 3.10+**，不需要安装任何第三方库。

```bash
git clone https://github.com/nihao654/math-motion-agent.git
cd math-motion-agent
```

### Windows

```bat
:: 生成一张集合维恩图
py 智能体架构\运行智能体.py "A={1,2,3}, B={2,3,4}，求 A∩B"

:: 跑全部测试
py 测试文件\运行测试.py
```

### macOS / Linux

```bash
# 生成一张集合维恩图
python3 智能体架构/运行智能体.py "A={1,2,3}, B={2,3,4}，求 A∩B"

# 跑全部测试
python3 测试文件/运行测试.py
```

输出会写入 `输出/`，直接双击 HTML 即可离线打开。也可以只给一份场景 JSON：

```bat
py 智能体架构\渲染场景.py 输出\水平集场景.json
py 智能体架构\渲染场景.py 输出\水平集场景.json --简略
```

> `.bat` 文件仅适用于 Windows；macOS / Linux 使用对应的 `python3` 命令并改用 `/` 路径分隔符。

## 图型矩阵

| 领域 | 图型 | `type` | 交互重点 |
|---|---|---|---|
| 数学分析 | 导数切线 | `derivative_tangent` | 割线随 `h → 0` 趋于切线；对照导数定义 |
| 高等代数 | 特征向量 | `eigen_directions` | 单位圆变形为椭圆；特征方向只拉伸、不转向 |
| 常微分方程 | 向量场 | `ode_vector_field` | 线性系统向量场、RK4 相轨线与稳定性 |
| 复变函数 | 保角映射 | `complex_conformal_map` | `z^p` 角度放大 `p` 倍；临界点除外 |
| 概率统计 | 中心极限 | `central_limit_theorem` | 标准化和的直方图随 `n` 增大趋于标准正态 |
| 近世代数 | Burnside 引理 | `group_action_contrast` | 平面 `D4` 与立体 `A4` 的着色计数 |
| 集合论 | 集合 | `set_theory_visualization` | 交、并、补、差、对称差、幂集、笛卡尔积、关系、子集、德摩根 |
| 线性代数 | 线性变换 | `linear_transform_2d` | 2×2 矩阵对平面点集的像、基向量像与行列式 |
| 最优化 | 最速下降 | `steepest_descent_path` | 等高线锯齿路径、精确线搜索、正交性 |
| 最优化 | 牛顿法 | `newton_quadratic` | 牛顿方向与最速下降方向对比 |
| 最优化 | 水平集 | `level_set_geometry` | 曲面切片、等高线、参数化 `r(t)` |
| 最优化 | FONC | `optimization_fonc_geometry` | 椭圆可行域、梯度、可行方向锥 |
| 拓扑 | 拓扑曲面 | `topology_surface_3d` | Klein 瓶、Möbius 带、环面、球面 |
| 微分几何 | 等距曲面族 | `differential_geometry_isometric_family` | 螺旋面 ↔ 悬链面的等距族 |
| 黎曼几何 | 平行移动 | `riemannian_holonomy` | 球面纬线上的平行移动与 holonomy |

## 一次运行发生了什么

```mermaid
flowchart LR
    A["一句话请求"] --> B["规则路由<br/>技能注册表"]
    B --> C["Scene JSON<br/>数学语义"]
    C --> D{"独立核验器<br/>复算结果"}
    D -- 通过 --> E["视图模型<br/>图元列表"]
    D -- 失败 --> X["拒绝生成<br/>正式 HTML"]
    E --> F["通用 Canvas 引擎<br/>2D / 3D"]
    F --> G["单文件 HTML<br/>离线可开"]
```

核验器只读 Scene JSON，不信任渲染器；渲染器只读已核验的 Scene，不参与数学判断。任何一步失败，都不会产出正式页面。

## 架构

三层，数据单向流动：

```
场景 JSON（数学语义）
        ↓
视图模型（图元列表：曲线 / 等高线 / 散点 / 箭头 / 三角面片 …）
        ↓
通用引擎（Canvas 2D：二维引擎 / 三维引擎）
        ↓
单文件 HTML
```

| 层 | 职责 | 关键文件 |
|---|---|---|
| 场景层 | 自然语言 → 数学语义；协议校验 | `技能_*.py`、`场景协议.py`、`技能注册表.py` |
| 适配层 | 任意场景压平成统一图元 | `适配_二维.py`、`适配_三维.py`、`图型注册表.py` |
| 引擎层 | 只认识图元，不认识具体数学对象 | `渲染_通用二维.py`、`渲染_通用三维.py`、`渲染_公共.py` |

**新增图型优先只写 JSON**，用 `渲染场景.py` 出图；只有新数学结构才需要写适配函数。旧的手写渲染器冻结维护，不鼓励再新增 `渲染_XXX.py`。

## 正确性保证

- **场景协议**：字段、类型、范围不合法不渲染；
- **精确计算**：集合运算、线性代数、几何量由 Python 完成，不交给模型；
- **独立核验**：核验器从 Scene JSON 重新算结果并对比；
- **渲染只读**：渲染器不自己“想”结果；
- **失败拒绝**：核验失败不生成正式 HTML；
- **可追溯**：每次运行写 `输出/运行记录.json`，包含技能、参数、核验项和轨迹。

回归测试覆盖路由、协议、计算、渲染与闭环，共 **159 项**：

```bat
py 测试文件\运行测试.py
```

## 扩展一张新图

1. 先取上下文包，只读与任务相关的内容：

   ```bat
   py 智能体架构\查文件.py "请画最速下降路径" --任务 加图型 --上下文
   ```

2. 已有同类图型：**只写场景 JSON**，用 `渲染场景.py` 直接出图；
3. 新数学结构：先生成骨架，再填数学并登记：

   ```bat
   py 智能体架构\新建图型.py 双曲抛物面 --维度 二维
   ```

4. 新参数曲面：在 `预设曲面.py` 的 `预设曲面` 表里加一条 + 一个求值函数；
5. 迭代用快测，提交前跑全量：

   ```bat
   py 测试文件\运行测试.py --快
   py 测试文件\运行测试.py
   ```

详细规则见 [`CONTRIBUTING.md`](CONTRIBUTING.md) 与 [`图型编写指南.md`](图型编写指南.md)。

## 关于大模型

**当前版本不调用任何大模型。**

- 路由是关键词打分；
- 参数抽取是正则；
- 模型客户端里的 `生成JSON()` 没有调用点；
- 设置 `.env` 里的 `LLM_API_KEY` / `LLM_MODEL` / `LLM_BASE_URL` **不会产生任何效果**。

这些变量和 `模型客户端.py` 只是为将来接入预留的位置。当前所有图形都能在不配置任何 key 的情况下生成。

## 边界与限制

- 集合部分只支持有限集合；区间 / 无限集合未完整支持；
- 维恩图最多 3 个集合；
- 自然语言解析是规则 + 表达式语法，不是任意语义；
- 三维使用 Canvas 2D + 画家算法，不是 WebGL；复杂曲面面片较多时可能偏慢；
- 三维参数曲面只允许走 `预设曲面.py` 的白名单，不接受自由文本表达式；
- 核验保证的是可计算结果的复算，不宣称自动证明任意数学命题。

## 项目结构

<details>
<summary>展开目录结构</summary>

```text
math-motion-agent/
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── CLAUDE.md
├── 图型编写指南.md
├── 项目导览.html
├── 技能说明.md
├── 黎曼几何技能说明.md
├── 几何研究方向.md
├── 启动示例.bat
├── 打开项目导览.bat
├── .gitignore / .gitattributes / .env.example
├── 文档/
│   ├── 横幅.svg
│   └── 截图/                  # README 与在线画廊使用的预览图
├── 智能体架构/                # 全部 Python 源码、架构说明、示例请求
├── 测试文件/                  # 159 项回归测试
├── 技能分类/                  # 按图型类别的检索索引
├── 展示素材/
│   └── 应用/                  # 四页动态演示（html + 场景 json + 说明）
└── 输出/                      # 场景 JSON 示例（生成物不入库）
```

</details>

## 贡献

欢迎 issue、场景 JSON、新的适配器和文档改进。提交前请确保全量测试全绿：

```bat
py 测试文件\运行测试.py
```

具体流程、命名约定与“不要新建 `渲染_XXX.py`”等硬性规则见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 许可证

[MIT](LICENSE) © 2026 Liu Zhanjun

---

<div align="center">
  <sub>把数学结果先核验，再让人看见。</sub><br>
  <sub>如果这个项目对你有帮助，欢迎点一个 ⭐ Star。</sub>
</div>
