// schema for CouponCard; keep editData keys and config keys identical.
export const schema = {
  editData: [
    { key: "title", name: "标题", type: "Text" },
    { key: "amount", name: "数值", type: "Number", range: [0,999] },
    { key: "code", name: "code", type: "Text" },
  ],
  config: {
    title: "示例文本",
    amount: 0,
    code: "示例文本",
  },
};
