import Button from '@odere-pro/ui-components-kit-react/Button';
import Field from '@odere-pro/ui-components-kit-react/Field';
import styles from './blocks.module.css';

const stores = [
  { value: 'harbour', label: 'Harbour' },
  { value: 'station', label: 'Station' },
];

export default function Report() {
  return (
    <div className={styles.blocks}>
      <div>
        <button type="button" popoverTarget="actions">
          More actions
        </button>
        <div id="actions" popover="auto" role="menu">
          <button type="button" role="menuitem">
            Copy the report
          </button>
          <button type="button" role="menuitem">
            Delete the report
          </button>
        </div>
      </div>
      <form method="post" action="/api/reports" encType="multipart/form-data">
        <Field label="Name of the report" name="report" />
        <Field label="Store" name="store" options={stores} />
        <label htmlFor="day">Day</label>
        <select id="day" name="day">
          <option value="monday">Monday</option>
          <option value="friday">Friday</option>
        </select>
        <label htmlFor="share">Share of the orders</label>
        <input id="share" name="share" type="range" />
        <label htmlFor="note">Note</label>
        <textarea id="note" name="note"></textarea>
        <label htmlFor="prices">Price list</label>
        <input id="prices" name="prices" type="file" />
        <Button
          label="Send the report"
          seal
          onClick={(event) => event.currentTarget.form?.requestSubmit()}
        />
        <button type="submit" hidden>
          Send the report
        </button>
      </form>
    </div>
  );
}
