import '@odere-pro/ui-components-kit-css/theme.css';
import './Orders.css';
import Button from '@odere-pro/ui-components-kit-react/Button';
import Dialog from '@odere-pro/ui-components-kit-react/Dialog';

const orders = ['order-1', 'order-2'];
const send = () => console.log('Send the orders here');

export default function Orders() {
  return (
    <>
      <h1>Open orders</h1>
      <h3>Orders of today</h3>
      <table>
        <tbody>
          {orders.map((order) => (
            <tr key={order}>
              <td>{order}</td>
              <td>
                <button>Don't send</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <input type="text" name="search" />
      <Button label="Add an order" seal />
      <Button label="Send the orders" variant="primary" seal data-ui-dialog-open="send" />
      <Dialog
        id="send"
        title="Send the orders?"
        confirmLabel="Send the orders"
        cancelLabel="Cancel"
        onconfirm={send}
      />
    </>
  );
}
