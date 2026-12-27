import DataTable from '@odere-pro/ui-components-kit-react/DataTable';
import Section from '@odere-pro/ui-components-kit-react/Section';
import styles from './AllOrders.module.css';

const orders = [
  ['order-1', 'Harbour', 'Pass', '12', '2026-12-28', 'Mira Holm'],
  ['order-2', 'Station', 'Fail', '31', '2026-12-29', 'Jon Alvarez'],
];
const head = 'order,store,result,minutes,delivery date,responsible person';
const csv = [head, ...orders.map((row) => row.join(','))].join('\n');

export default function AllOrders() {
  return (
    <div className={styles.blocks}>
      <Section id="week" title="This week">
        <DataTable caption="Orders of this week" csv={csv} />
      </Section>
    </div>
  );
}
