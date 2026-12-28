import AppNav from '@odere-pro/ui-components-kit-react/AppNav';
import Frame from '@odere-pro/ui-components-kit-react/Frame';
import ModeSwitch from '@odere-pro/ui-components-kit-react/ModeSwitch';
import PageTitle from '@odere-pro/ui-components-kit-react/PageTitle';
import Orders from './pages/Orders.tsx';
import NewOrder from './pages/NewOrder.tsx';

const orders = {
  label: 'Orders',
  href: '/',
  title: 'Open orders',
  lead: 'Each order that is not closed yet.',
  content: <Orders />,
};
const newOrder = {
  label: 'New order',
  href: '/order',
  title: 'New order',
  lead: 'Send an order to a store.',
  content: <NewOrder />,
};
const pages = [orders, newOrder];

export default function App() {
  const page = pages.find(({ href }) => href === location.pathname) ?? orders;
  const items = pages.map(({ label, href }) => ({
    label,
    href,
    icon: 'folder' as const,
    current: href === page.href,
  }));

  return (
    <>
      <title>{page.title}</title>
      <Frame
        leftLabel="Pages"
        skipLabel="Skip to the content"
        left={
          <>
            <AppNav label="Pages" appName="Store desk" menuLabel="List of pages" items={items} />
            <ModeSwitch
              dark="Dark"
              light="Light"
              toDark="Switch to dark mode"
              toLight="Switch to light mode"
            />
          </>
        }
        header={<PageTitle title={page.title} lead={page.lead} />}
      >
        {page.content}
      </Frame>
    </>
  );
}
