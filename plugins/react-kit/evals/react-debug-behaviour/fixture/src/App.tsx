import { useEffect, useState } from 'react';
import Order from './pages/Order.tsx';

const one = { id: 'one', store: 'Harbour' };
const two = { id: 'two', store: 'Station' };
const orders = [one, two];

export default function App() {
  const [address, setAddress] = useState(location.hash);

  useEffect(() => {
    const read = () => setAddress(location.hash);
    addEventListener('hashchange', read);
    return () => removeEventListener('hashchange', read);
  }, []);

  const order = orders.find(({ id }) => address === `#/orders/${id}`) ?? one;

  return (
    <>
      <nav aria-label="Pages">
        <a href="#/orders/one">Order one</a> <a href="#/orders/two">Order two</a>
      </nav>
      <main>
        <Order order={order} />
      </main>
    </>
  );
}
