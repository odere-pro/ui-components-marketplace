import ModeSwitch from '@odere-pro/ui-components-kit-react/ModeSwitch';
import Orders from './pages/Orders.tsx';

export default function App() {
  return (
    <>
      <ModeSwitch
        dark="Dark"
        light="Light"
        toDark="Switch to dark mode"
        toLight="Switch to light mode"
      />
      <main>
        <Orders />
      </main>
    </>
  );
}
