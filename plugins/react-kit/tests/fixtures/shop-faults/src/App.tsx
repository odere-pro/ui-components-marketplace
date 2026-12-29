import ModeSwitch from '@odere-pro/ui-components-kit-react/ModeSwitch';
import Orders from './pages/Orders.tsx';

export default function App() {
  return (
    <>
      <ModeSwitch label="Dark mode" />
      <main>
        <Orders />
      </main>
    </>
  );
}
