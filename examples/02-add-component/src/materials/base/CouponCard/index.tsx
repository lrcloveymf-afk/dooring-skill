import React from 'react';
import styles from './index.less';

interface CouponCardProps {
  title: any;
  amount: any;
  code: any;
  isTpl?: boolean;
}

const CouponCard = (props: CouponCardProps) => {
  const { title, amount, code, isTpl } = props;

  if (isTpl) {
    return <div className={styles.tpl}>标题</div>;
  }

  return (
    <div className={styles.wrap}>
      <div className={styles.main}>{title}</div>
    </div>
  );
};

export default CouponCard;
