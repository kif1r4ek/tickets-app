import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import App from './presentation/App';
import { NotificationsProvider } from './presentation/components/Notifications';
import './styles.css';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <NotificationsProvider>
      <App />
    </NotificationsProvider>
  </StrictMode>,
);
