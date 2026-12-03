# 上游勘察报告（M0）

> 项目：`dooring-skill` —— 面向 AI Agent 的 h5-Dooring 组件开发技能包
> 阶段：M0 上游勘察（只读勘察，不修改、不 fork 上游仓库）
> 报告版本：v1.0
> 产出时间：2026-12-03

---

## 1. 勘察对象与取样基线

| 项目 | 值 |
| --- | --- |
| 仓库 | `https://github.com/MrXujiang/h5-Dooring` |
| 默认分支 | `master` |
| **取样 commit** | `4fa558402807af1dce18bd5235446d3c477884d6` |
| commit 时间 | 2026-07-20 23:40:48 +0800（`Update readme.md`） |
| Stars / Forks | 10,020 / 1,816 |
| 官网 / Demo | https://dooring.vip |
| 仓库内版本号 | `package.json` → `"name": "h5-dooring"`, `"version": "1.3.0"` |
| 文档版本号 | `readme.md` badge 仍写 `1.2`（**已过期**，以 package.json 为准） |
| 文件规模 | 385 个文件（`website/` 子站约 22 MB，不属于编辑器主体） |

> 说明：上游 `master` 的 HEAD 含大量英文重写注释与 `Optimized DynamicEngine` 一类改动痕迹，历史版本实现可能存在差异。本报告所有结论均对应上述 commit，不对外部版本做兼容承诺。

---

## 2. License 结论（M0 阻塞项）

**结论：上游为 GPL-3.0，强 copyleft。**

| 证据 | 内容 |
| --- | --- |
| `LICENSE` | GNU GENERAL PUBLIC LICENSE Version 3, 29 June 2007 全文（674 行） |
| `package.json` | `"license": "GPL-3.0"` |
| `readme.md` | badge `license:GPL3.0` |
| `doc/` 文档 | 属同一仓库的衍生物，同样受 GPL-3.0 约束 |

### 对本项目的约束

1. **不得复制**上游源码、`.less` 样式、文档正文段落进本仓库。
2. 本仓库自身可声明 **MIT**，但仅覆盖本项目原创代码与文字；README 与 LICENSE 必须明确声明：
   - 上游 h5-Dooring 为 GPL-3.0，本项目**不包含**其任何代码；
   - 本项目仅提供**独立编写的**规范描述、JSON Schema 与自造示例数据；
   - JSON 数据结构、字段名属于"事实/接口信息"，可以描述，但不代表获得上游代码授权。
3. 技能包中的示例 DSL 与示例组件均为**自造内容**，不含上游素材图、字体、图标。
4. 若后续需要真正"再分发上游代码"（例如把组件样例随仓库发布），必须改用 GPL-3.0 兼容许可或删除该部分。

**判定：license 明确，不构成阻塞。** 任务报告中"license 限制再分发"风险项据此关闭，转为"只写规范 + 自造样例"的实施约束。

---

## 3. 技术栈实况

| 维度 | 实际值 |
| --- | --- |
| 框架 | React `^16.12.0` + ReactDOM `^16.12.0`（**无 17/18**） |
| 应用框架 | umi `^3.2.19` + dva（immer） |
| UI 库 | antd `^4.7.0` |
| 语言 | TypeScript `^4.0.2` |
| 拖拽 / 布局 | react-dnd `^11.1.3`、react-grid-layout `^1.0.0`、react-dnd-html5-backend |
| 图表 | @antv/f2、@visactor/vchart |
| 富文本 | braft-editor |
| 移动端组件库 | zarm `^2.5.1` |

**对技能包的直接影响：**

- 生成的自定义组件必须按 **React 16 + AntD 4** 写（函数组件 + Hooks，不用 React 18 的 `createRoot` / `useId` / concurrent 特性）。
- 组件 props 以"平铺键值"的形式从 `config` 传入（`<LazyComponent {...config} isTpl={isTpl} />`），不做 `{data}` 包装。
- 上游 `npm run start` 系列脚本带 `NODE_OPTIONS=--openssl-legacy-provider`，暗示目标 Node 为 16/17；**Node 18+ 运行 umi3 dev 存在 webpack4 OpenSSL 兼容风险**。技能包只承诺"代码可被编辑器正确加载"，不承诺在任意 Node 版本复现上游 dev server。

> 与前序认知的偏差：报告原定"React 16/17 兼容"，实测上游为 **16.12 单栈**。建议 SKILL.md 统一表述为"React 16.12 + AntD 4"。

---

## 4. 组件模型

### 4.1 三件套结构

每个组件位于 `src/materials/<category>/<Type>/`，由三部分组成：

| 文件 | 作用 | 关键点 |
| --- | --- | --- |
| `index.tsx` | React 组件本体 | 接收 `config` 平铺字段 + `isTpl`；`isTpl` 为 true 时是编辑器里的缩略/占位形态 |
| `schema.ts` | 组件协议 | `export const schema = { editData, config }`；`editData` 驱动右侧属性面板，`config` 是默认数据 |
| `template.ts` | 组件元信息 | `{ type, h, displayName }`，`h` 是**画布网格行数**（1 行 = 2px，见 §5.2） |
| `index.less` | 样式（非必需） | 组件私有样式，命名需避免全局冲突 |

此外需要在 `src/materials/<category>/template.ts` 中登记该组件（供左侧组件面板使用）。

### 4.2 分类与组件清单

| 分类目录 | 数量 | 组件（type） |
| --- | --- | --- |
| `base` | 13 | Carousel, Form, Header, Icon, Image, List, LongText, Notice, Qrcode, RichText, Tab, Text, WhiteTpl |
| `media` | 4 | Video, Audio, Map, Calendar |
| `visual` | 5 | Chart, Line, Pie, Area, XProgress |
| `shop` | 5 | ZhuanLan, List, Tab, Coupons, CardLabel |

合计 27 个目录 / **25 个唯一 type**。

**⚠ 已知的 type 撞名：** `List` 与 `Tab` 在 `base` 和 `shop` 下各有一份实现。`src/materials/schema.ts` 按 `base → media → visual → shop` 顺序展开合并，**后者的同名 key 会覆盖前者**。因此运行态下 `List`/`Tab` 实际取 `shop` 版本，面板与画布可能表现不一致。技能包规则：生成自定义组件时**禁止使用与既有 type 相同的名字**（校验脚本需给出 warning）。

### 4.3 分类字符串的既存 Bug（必读）

`src/core/DynamicEngine.tsx:42`：

```ts
export type ComponentsType = "media" | "base" | "visible" | "shop";
```

而 `src/materials/visual/template.ts` 给每个可视化组件打的 `category` 是字符串 **`"visual"`**。

`src/pages/editor/Container.tsx:271` 把 `componentsType="visible"` 传给缩略预览，`DynamicEngine` 据此 `import(\`@/materials/visible/${type}\`)` —— 该路径不存在，被 `getLazyComponent` 的 `catch` 回退成 `@/materials/base/Text`。

**结论：**

- 数据与源码里应写 `category: "visual"`（以 `visual/template.ts` 与拖拽值为准）；
- `"visible"` 是编辑器侧的历史拼写，属上游既有缺陷，技能包不跟随；
- 技能包 `validate_dsl.py` 应把 `category` 枚举固定为 `base | media | visual | shop`。

### 4.4 公共样式字段

`src/materials/common.ts`：

```ts
interface ICommonBaseType {
  baseTop?; baseLeft?; baseRadius?; baseRotate?;
  baseScale?; baseHeight?; baseWidth?; isTpl?: boolean;
}
export const baseConfig = { baseTop: Number, baseLeft: Number, baseRadius: Number,
  baseRotate: Number, baseScale: Number, baseHeight: Number, baseWidth: Number };
export const baseDefault = { baseScale: 100, baseHeight: 100, baseWidth: 100,
  baseTop: 0, baseLeft: 0, baseRadius: 0, baseRotate: 0 };
```

实测**只有 `Header`、`Image`、`List` 三个组件**把 `...baseConfig` / `...baseDefault` 展开进 `editData` / `config`。技能包不得假设所有组件都有这 7 个键 —— 自定义组件如需这些能力，必须自行显式声明。

---

## 5. 页面 DSL

### 5.1 顶层字段表（来源：`doc/zh/guide/deployDev/api.md` 官方样例 + 源码结构交叉验证）

| 层级 | 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- | --- |
| root | `pageConfig` | object | 是 | 页面级配置，见 §5.3 |
| root | `tpl` | array | 是 | 页面组件数组，顺序 = 画布叠放顺序 |
| tpl[] | `id` | string | 是 | 节点唯一 id，`uuid(6,10)` 生成，如 `"879742"` |
| tpl[] | `item` | object | 是 | 组件实例载荷 |
| item | `type` | string | 是 | 组件类型，须命中 §4.2 清单（或自定义 type） |
| item | `config` | object | 是 | 组件数据，键必须与 `editableEl[].key` 一致 |
| item | `h` | number | 是 | 组件高度（网格行数），与 `point.h` 一致 |
| item | `editableEl` | array | 是 | 属性面板描述，见 §5.4 |
| item | `category` | string | 是 | `base \| media \| visual \| shop` |
| item | `x` | number | 否 | 面板预览用的序号；可直接省略，省略时编辑器走 `uuid` 分支 |
| tpl[] | `point` | object | 是 | react-grid-layout 布局对象，见 §5.2 |
| tpl[] | `status` | string | 是 | 固定 `"inToCanvas"` |

**关键命名差异（易错点）：** 源码 `schema.ts` 里字段叫 **`editData`**，序列化到页面 JSON 后字段叫 **`editableEl`**（`src/pages/editor/SourceBox.tsx:22-29` 把 `schema[type].editData` 赋给 `editableEl`）。技能包文档必须同时给出两个名字并说明映射关系。

### 5.2 `point`（react-grid-layout 布局）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `i` | string | 布局项标识，形如 `"x-<index>"` |
| `x` | number | 列偏移（0–24） |
| `y` | number | 行偏移 |
| `w` | number | 列宽；默认 24（`Icon` 为 3） |
| `h` | number | 行高 = `item.h` |
| `isBounded` | boolean | 固定 `true` |

`src/core/renderer/ViewRender.tsx` 中 `<GridLayout cols={24} rowHeight={2} margin={[0,0]}>`，所以 **1 个网格行 = 2px**：`h: 82` ≈ 164px 高。技能包中凡出现"高度"，必须注明单位是"网格行"而非像素。

拖入画布的构造逻辑（`src/pages/editor/TargetBox.tsx:62-77`）：

```js
payload = {
  id: uuid(6, 10),
  item,
  point: { i: `x-${pointData.length}`, x: 0, y: ceil(yPx / 2), w: item.type === "Icon" ? 3 : 24, h: item.h, isBounded: true },
  status: "inToCanvas",
};
```

### 5.3 `pageConfig`

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | string | 页面标题 |
| `bgColor` | string | 页面背景色，`ViewRender` 直接读取 |
| `bgImage` | `Upload[]` | 页面背景图数组，渲染取 `bgImage[0].url` |

> 注意不一致：`api.md` 的保存示例只出现 `{ bgColor, title }`，但 `ViewRender.tsx` 会读 `bgImage[0].url`。技能包应把 `bgImage` 标为"可选，但若存在必须是 Upload 数组"，避免生成 `bgImage: "url"` 这类字符串写法。

### 5.4 `editableEl[]` 元素

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `key` | string | 是 | 对应 `config` 的键名 |
| `name` | string | 是 | 面板展示名（中文） |
| `type` | string | 是 | 控件类型，见 §6 |
| `range` | `[number, number]` | 否 | 数值型控件的上下限，常配 `type: "Number"` |

### 5.5 完整的节点样例（最小可渲染）

```json
{
  "id": "879742",
  "item": {
    "type": "Text",
    "config": { "text": "我是文本", "color": "rgba(60,60,60,1)", "fontSize": 18, "align": "center", "lineHeight": 2 },
    "h": 20,
    "editableEl": [
      { "key": "text", "name": "文本内容", "type": "Text" },
      { "key": "color", "name": "文本颜色", "type": "Color" },
      { "key": "fontSize", "name": "文字大小", "type": "Number", "range": [12, 24] },
      { "key": "align", "name": "对齐方式", "type": "Select" }
    ],
    "category": "base"
  },
  "point": { "i": "x-0", "x": 0, "y": 13, "w": 24, "h": 20, "isBounded": true },
  "status": "inToCanvas"
}
```

---

## 6. `type` 受控枚举：15 种（实证）

`src/components/FormComponents/types.ts` 定义、`src/core/renderer/FormRender.tsx` 按分支渲染 —— **实际支持 15 种**：

`Text` · `TextArea` · `Number` · `MutiText` · `Color` · `Select` · `Radio` · `Switch` · `Upload` · `DataList` · `CardPicker` · `Table` · `Pos` · `FormItems` · `RichText`

### 与上游文档的冲突（重要）

`doc/zh/guide/componentDev/componentStructure.md`（第 158–176 行）列出 **17 种**，多出 `FileList` 与 `InteractionData`。**这两个 type 在开源版代码中不存在**（`FormRender.tsx`、`FormComponents/types.ts` 均无对应实现与接口）。

处理方式：

- 技能包枚举以**代码实证的 15 种**为准；
- `references/editdata-types.md` 中以附录形式记录这两个 type 为 **"未验证 / 开源版不存在"**，禁止在示例与模板中使用；
- `validate_dsl.py` 遇到未知 type 输出 `error: unknown-editable-type`，并提示"是否使用了企业版独有类型"。

### 值形态速查

| type | 值形态 |
| --- | --- |
| `Text` / `TextArea` / `RichText` | `string` |
| `Number` | `number` |
| `Color` | `string`（`rgba(r,g,b,a)` 或 `#hex`） |
| `Select` / `Radio` / `CardPicker` | `string`（须命中组件内声明的选项） |
| `Switch` | `boolean` |
| `MutiText` | `string[]` |
| `Upload` | `Array<{ uid: string; name: string; status: "done"; url: string }>` |
| `Pos` | `[number \| undefined, number \| undefined]` |
| `Table` | `Array<{ name: string; value: number }>` |
| `DataList` | `Array<{ id: string; title: string; desc?: string; link?: string; type?: string; imgUrl: Upload }>` |
| `FormItems` | `Array<{ id: string; type: "Text" \| "MyTextTip" \| "Number" \| "Textarea" \| "MyRadio" \| "MyCheckbox" \| "MySelect" \| "Date"; label: string; placeholder?: string; options?: {label,value}[]; required?: boolean }>` |

---

## 7. 5 个组件样例（M0 验收项）

以下均为上游仓库中的**真实路径**，可作为"标准写法"参照（阅读时仅取协议与字段，不得复制代码/样式）：

| # | 路径 | type | `template.h` | `editData` 键 | 覆盖能力 |
| --- | --- | --- | --- | --- | --- |
| 1 | `src/materials/base/Text/` | `Text` | 20 | text, color, fontSize, align, lineHeight | 最小组件：Text/Color/Number/Select |
| 2 | `src/materials/base/Image/` | `Image` | 80 | baseTop…baseWidth, translate, align, titText, titFontSize, titColor, titFontWeight, subTit*, imgUrl, round | `...baseConfig` 公共样式 + `Upload` + `Pos` |
| 3 | `src/materials/base/Carousel/` | `Carousel` | 82 | direction, down, left, swipeable, round, autoPlay, imgList | `Radio` / `Switch` / `DataList` 列表型编辑器 |
| 4 | `src/materials/base/Form/` | `Form` | 172 | title, fontSize, titColor, titWeight, bgColor, btnColor, btnTextColor, api, formControls | 最复杂：`FormItems` 嵌套表单 + 接口字段 |
| 5 | `src/materials/visual/Chart/` | `Chart` | 102 | title, size, color, paddingTop, data | `Table` 结构化数据 + 图表类 render |

五者合并覆盖：文本类、图片上传、列表型、表单型、图表型，以及 8 种以上控件类型，足以支撑 M1 的 5 份示例 JSON。

---

## 8. API 层现状与可用性

### 8.1 前端

- `src/utils/req.ts:8`：`baseURL = isDev ? "http://localhost:3000/xxx" : "http://xxxxx"`，注释写明"服务器地址需要自己配置和开发"。
- `src/pages/editor/preview.tsx:60`：占位 `/xxx/xxx/你的自定义接口地址`。
- **结论：开源版前端不连任何真实后端**，接口调用链是"演示骨架"。

### 8.2 仓库内是否有服务端

- 无 `server/` 目录；根 `server.js` 是 Koa 静态服务 + 两个渲染相关路由（`/dooring/render` 存 HTML、`/html*` 回吐），**无业务 API**；`tool/` 下为构建脚本与模板案例。
- **结论：开源仓不含业务后端，`api.md` 中记录的端点在 OSS 版无实现。**

### 8.3 可引用的端点（文档级证据，统一前缀 `/api/v0`）

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/visible/h5/get?id=<tid>` | 取页面，返回 `{ pageConfig, tpl }` |
| POST | `/visible/h5/save` | 存页面，入参 `{ pageConfig?, tpl, tid }` |
| DELETE | `/visible/h5/del` | 删页面 |
| POST | `/visible/tpl/save` | 存模板，入参 `{ name, cate, img?, tpl, pageConfig? }` |
| DELETE | `/visible/tpl/del` | 删模板 |
| GET | `/visible/tpls/free` | 免费模板列表 |
| POST | `/vip/h5/form/post` | 提交表单数据 |
| POST | `/vip/h5/form/import` | 导入表单数据 |
| DELETE | `/vip/h5/form/del` | 删除表单数据 |
| POST | `/vip/check` / `/vip/checkout` | 授权校验 / 下单 |
| GET | `/vip/all` / `/vip/add` / `/vip/edit` / `/vip/del` | 授权记录 CRUD |
| GET | `/vip/gcode` / `/vip/gcode/get` | 授权码 |

> `api.md` 的"文件上传"与"数据统计"章节为空，说明上游对这两块无公开契约。

### 8.4 对 `fetch_dooring_api.py` 的设计约束

1. 默认关闭，必须显式 `--base-url`；
2. 只允许 `GET`（或按白名单允许 `POST /visible/h5/*` 的只读场景），**禁止** `/vip/*` 写操作与授权码读取；
3. 不落盘凭据，不写 cookie、不带 `authorization`；
4. 对占位地址（含 `xxx`、`localhost:3000`）直接报错退出，避免"看似联网成功实则空转"。

---

## 9. 页面数据在编辑器中的流转（用于 DSL 可信度评级）

| 环节 | 证据 | 结论 |
| --- | --- | --- |
| 保存 | `src/pages/editor/models/editorModal.js` → `state.pointData` 持久化到 `localStorage["userData"]` | 编辑器状态机以 `pointData` 数组为核心 |
| 恢复 | 同上 reducer 从 `localStorage` 读 | 可复现 |
| 预览 | `src/pages/editor/preview.tsx` 读 `localStorage["pointData"]` + `["pageConfig"]`，传 `<ViewRender pageData={pageConfig} pointData={...}/>` | `pageConfig` 与 `tpl` 是两个独立存储键 |
| 导出 | `Header/index.tsx:132-136` `downLoadJson` 直接序列化 `pointData` | **导出的 JSON 只有 `tpl` 数组，没有 `pageConfig` 信封** |
| 保存到服务端 | `req.post("/visible/tpl/save", { name, tpl: pointData })` | 同上，信封在服务端拼 |

**可信度评级：**

- `tpl` 节点结构：**高**（源码 + 官方文档双向印证）；
- `pageConfig` 顶层信封：**中**（文档有完整样例，源码只读不写，导出功能不含它）；
- `pageConfig.bgImage`：**低**（仅渲染端读取，保存链路未见写入）。

技能包 JSON Schema 应对"中/低"字段加 `x-confidence` 注解，README 标注"实验性"。

---

## 10. 对技能包设计的直接结论

1. **SKILL.md 技术口径**：React 16.12 + AntD 4；组件三件套四文件；`editData` ↔ `editableEl` 必须成对说明。
2. **受控枚举**：`type` 用 15 种；`category` 用 `base | media | visual | shop`（不含 `visible`）。
3. **DSL 顶层**：`{ pageConfig, tpl }`；节点必备 `id / item{type,config,h,editableEl,category} / point / status`。
4. **命名冲突防护**：`List`、`Tab` 已被占用（且存在 base/shop 双实现），scaffold 脚本要检查重名。
5. **高度单位**：一律写"网格行（1 行 = 2px）"。
6. **API 章节**：标注"文档级证据 / OSS 未实现"，`fetch_dooring_api.py` 默认关闭且只读。
7. **GPL 隔离**：仓库只放原创文字、自造 JSON、自动生成的 Schema，不放任何上游代码片段。
8. **待确认项登记**：`FileList`、`InteractionData`、`bgImage` 写入链路、企业版独有能力。

---

## 11. 未验证 / 待确认清单

| # | 事项 | 当前状态 | 处理建议 |
| --- | --- | --- | --- |
| 1 | `FileList`、`InteractionData` 两种 `type` | 文档有、代码无 | 标"未验证"，禁止使用 |
| 2 | `pageConfig.bgImage` 的写入路径 | 只在渲染端读取 | 标"可选、低置信度" |
| 3 | 上传接口与文件存储 | `api.md` 章节为空 | 不写实现细节，只写"Upload 结构" |
| 4 | 数据统计 / 埋点 | 无公开契约 | 不纳入 v0.1 |
| 5 | 上游 dev server 在 Node 18+ 的可运行性 | 未实测（`--openssl-legacy-provider` 提示需 Node 16/17） | 技能包不承诺本地起服务 |
| 6 | 企业版独有能力（动画编排、模板库、代码下载） | 不开源 | 明确排除，写入 Non-goals |
| 7 | 上游历史版本差异 | 仅核对取样 commit | README 注明取样版本 |

---

## 12. 工具链状态（供 M2/M3 参考，非 M0 验收项）

- 本机 **无 Rust 工具链**（`cargo`/`rustc` 均不可用）。
- `aigent` 上游项目为 `wkusnierczyk/aigent`，提供 **Windows x86_64 预编译二进制**，无需 Rust 即可安装。
- 其子命令：`init` / `new` / `validate` / `check` / `format` / `score` / `probe` / `test` / `build`。
- **⚠ 退出码陷阱**：`aigent score` 除非 100/100 否则退出码为 1。因此 CI 的"≥85 阈值"必须**解析输出分数**再判断，不能依赖退出码。

---

## 13. M0 验收自检

| 验收标准 | 状态 |
| --- | --- |
| `docs/upstream-audit.md` 产出 | ✅ |
| 含 license 结论且不为"未知" | ✅ GPL-3.0，含隔离方案 |
| 含 React / Umi 版本 | ✅ React 16.12 / umi 3.2.19 / AntD 4.7 |
| 含 ≥ 3 个组件样例路径（实为 5 个） | ✅ §7 |
| 含 DSL 顶层字段表 | ✅ §5.1 |
| 未修改 / 未 fork 上游仓库 | ✅ 只读调查 + 本地浅克隆 |
| 未复制上游代码或文档正文进本仓库 | ✅ 全文原创表述 |

**下一步（M1）：** 以本报告 §5、§6 为依据，固化 `references/dooring-dsl.schema.json`（JSON Schema 2020-12）与 `references/types/dooring.d.ts`，并用 5 个组件样例各造一份合法页面 JSON 做正例回归。