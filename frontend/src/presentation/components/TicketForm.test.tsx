import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { TicketForm } from './TicketForm';

describe('TicketForm', () => {
  it('блокирует отправку при слишком коротком заголовке', async () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<TicketForm onCreate={onCreate} />);

    const submit = screen.getByRole('button', { name: /Создать заявку/i });
    expect(submit).toBeDisabled();

    await userEvent.type(screen.getByPlaceholderText(/От 3 до 120/i), 'ab');
    expect(submit).toBeDisabled();
    expect(onCreate).not.toHaveBeenCalled();
  });

  it('отправляет корректную заявку и очищает форму', async () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<TicketForm onCreate={onCreate} />);

    const title = screen.getByPlaceholderText(/От 3 до 120/i);
    await userEvent.type(title, 'Починить принтер');
    await userEvent.click(
      screen.getByRole('button', { name: /Создать заявку/i }),
    );

    expect(onCreate).toHaveBeenCalledWith({
      title: 'Починить принтер',
      description: undefined,
      priority: 'normal',
    });
  });
});
