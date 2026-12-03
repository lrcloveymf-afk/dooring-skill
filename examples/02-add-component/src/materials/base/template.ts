import CouponCard from "./CouponCard/template";

const baseTemplate = [CouponCard];

const BasicTemplate = baseTemplate.map((v) => {
  return { ...v, category: "base" };
});

export default BasicTemplate;