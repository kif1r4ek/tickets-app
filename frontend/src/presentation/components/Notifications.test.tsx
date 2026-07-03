import { describe, expect, it } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { NotificationsProvider, useNotifications } from './Notifications';

function Harness() {
  const { notify, confirm } = useNotifications();
  return (
    <div>
      <button onClick={() => notify('Готово', 'success')}>toast</button>
      <button
        onClick={async () => {
          const ok = await confirm('Удалить?');
          notify(ok ? 'да' : 'нет', 'info');
        }}
      >
        ask
      </button>
    </div>
  );
}

const renderHarness = () =>
  render(
    <NotificationsProvider>
      <Harness />
    </NotificationsProvider>,
  );

describe('Notifications', () => {
  it('показывает тост по notify()', async () => {
    renderHarness();
    await userEvent.click(screen.getByText('toast'));
    expect(screen.getByText('Готово')).toBeInTheDocument();
  });

  it('confirm() резолвится true при подтверждении', async () => {
    renderHarness();
    await userEvent.click(screen.getByText('ask'));
    expect(screen.getByRole('dialog')).toBeInTheDocument();
    await userEvent.click(screen.getByText('Подтвердить'));
    await waitFor(() => expect(screen.getByText('да')).toBeInTheDocument());
  });

  it('confirm() резолвится false при отмене', async () => {
    renderHarness();
    await userEvent.click(screen.getByText('ask'));
    await userEvent.click(screen.getByText('Отмена'));
    await waitFor(() => expect(screen.getByText('нет')).toBeInTheDocument());
  });
});
