/**
 * dooring-dev — h5-Dooring page DSL type definitions
 *
 * 1:1 mirror of `references/dooring-dsl.schema.json` ($defs names are PascalCased here).
 * Independently authored for the dooring-dev skill. Contains no code from the
 * upstream h5-Dooring project (GPL-3.0).
 *
 * Verified against upstream commit 4fa558402807af1dce18bd5235446d3c477884d6.
 * Fields marked @confidence low/medium are inferred or only partially verified —
 * see docs/upstream-audit.md for the evidence trail.
 */

/** Component category directory. Custom components must register under one of these. */
export type Category = "base" | "media" | "visual" | "shop";

/**
 * The 15 property-panel control types implemented by the open-source editor.
 *
 * NOTE: upstream docs list 17 types, adding `FileList` and `InteractionData`.
 * Neither exists in the open-source code path, so they are intentionally absent.
 */
export type EditableType =
  | "Text"
  | "TextArea"
  | "Number"
  | "Color"
  | "Select"
  | "Radio"
  | "Switch"
  | "Upload"
  | "MutiText"
  | "DataList"
  | "CardPicker"
  | "Table"
  | "Pos"
  | "FormItems"
  | "RichText";

/** Choice entry for Select / Radio / CardPicker, and for FormItem options. */
export interface Option {
  label: string;
  value: string | number;
}

/** One uploaded file descriptor. The value of an `Upload` field is `UploadItem[]`. */
export interface UploadItem {
  uid: string;
  name: string;
  status: "done";
  url: string;
}

/**
 * The value of a `Pos` field: exactly two components, either may be null.
 * Upstream type is `(number | undefined)[]`; null is accepted as a JSON-safe stand-in.
 */
export type Pos = [number | null, number | null];

/** One row of a `Table` field. */
export interface TableRow {
  name: string;
  value: number;
}

/** One entry of a `DataList` field. */
export interface DataListItem {
  id: string;
  title: string;
  desc?: string;
  link?: string;
  type?: string;
  /** Singular key name, but holds an array. */
  imgUrl?: UploadItem[];
}

/** Nested form control names are NOT the same as panel types. */
export type FormControlType =
  | "Text"
  | "MyTextTip"
  | "Number"
  | "Textarea"
  | "MyRadio"
  | "MyCheckbox"
  | "MySelect"
  | "Date";

/** One field of a `FormItems` field. */
export interface FormItem {
  id: string;
  type: FormControlType;
  label: string;
  placeholder?: string;
  required?: boolean;
  options?: Option[];
}

/**
 * Expected JavaScript shape of `NodeItem.config[key]` for each editable type.
 * Documentation only — TypeScript cannot infer this from the DSL document.
 */
export interface ValueByEditType {
  Text: string;
  TextArea: string;
  RichText: string;
  Number: number;
  Color: string;
  Select: string;
  Radio: string;
  CardPicker: string;
  Switch: boolean;
  MutiText: string[];
  Upload: UploadItem[];
  Pos: Pos;
  Table: TableRow[];
  DataList: DataListItem[];
  FormItems: FormItem[];
}

/** One property-panel control. Corresponds to an entry of `schema.ts` `editData`. */
export interface EditableField {
  /** Key inside `NodeItem.config` which this control edits. */
  key: string;
  /** Label shown in the panel. */
  name: string;
  type: EditableType;
  /** Bounds for `type: "Number"`. */
  range?: [number, number];
  /** For `type: "Upload"`: enable crop UI. */
  isCrop?: boolean;
  /** For `type: "Upload"`: crop aspect ratio. */
  cropRate?: number;
  isCropUp?: boolean;
  /** For `type: "Number"`: increment. */
  step?: number;
  placeholder?: string;
  /** Choices for `Radio` / `Select`. */
  options?: Option[];
  unit?: string;
  desc?: string;
  disable?: boolean;
  required?: boolean;
  /** Extension escape hatch: any `x-*` key is allowed. */
  [extension: `x-${string}`]: unknown;
}

/**
 * react-grid-layout placement. The renderer uses `cols=24, rowHeight=2, margin=[0,0]`,
 * therefore `h` is measured in ROWS of 2px, not pixels.
 */
export interface GridPoint {
  /** Layout key, conventionally `x-<index>`. */
  i: string;
  /** Column offset, 0..23. */
  x: number;
  y: number;
  /** Column span, 1..24. Full width is 24; the Icon component uses 3. */
  w: number;
  /** Row span. Must equal `NodeItem.h`. */
  h: number;
  isBounded: true;
  minW?: number;
  minH?: number;
  static?: boolean;
  moved?: boolean;
  [extension: `x-${string}`]: unknown;
}

/** Component payload. The serialized field is `editableEl`, while source schemas name it `editData`. */
export interface NodeItem {
  /** PascalCase component type, 2-32 chars. */
  type: string;
  /**
   * Component data. Invariant: `Object.keys(config)` must equal the set of
   * `editableEl[].key`. Upstream does not enforce this; dooring-dev validation does.
   */
  config: Record<string, unknown>;
  /** Height in grid rows (1 row = 2px). */
  h: number;
  editableEl: EditableField[];
  category: Category;
  /** Panel preview index. @confidence low */
  x?: number;
  [extension: `x-${string}`]: unknown;
}

/** One component instance on the canvas. */
export interface PageNode {
  /** Unique within the document; upstream uses uuid(6,10). */
  id: string;
  item: NodeItem;
  point: GridPoint;
  /** Always `inToCanvas` for nodes placed on the canvas. */
  status: "inToCanvas";
  [extension: `x-${string}`]: unknown;
}

/** Page-level configuration. */
export interface PageConfig {
  /** Page title. */
  title: string;
  /** Page background color. */
  bgColor?: string;
  /**
   * Page background image. The renderer reads `bgImage[0].url`,
   * so a bare string is invalid here.
   * @confidence low — only the render path reads it; no verified write path.
   */
  bgImage?: UploadItem[];
  /** Reserved metadata bag. @confidence low */
  baseInfo?: Record<string, unknown>;
  [extension: `x-${string}`]: unknown;
}

/** Root document. */
export interface DooringPage {
  pageConfig: PageConfig;
  /** Array order is the canvas stacking order (last drawn on top). */
  tpl: PageNode[];
  /** Optional non-rendered bookkeeping; the editor ignores it. */
  "x-meta"?: {
    generator?: string;
    version?: string;
    [key: string]: unknown;
  };
}