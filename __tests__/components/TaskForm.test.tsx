import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react-native';
import { TaskForm } from '../../src/components/TaskForm';

// Se aísla el callback del componente padre para observar únicamente el contrato de TaskForm.
const createOnSubmitMock = () => jest.fn<void, [string]>();

describe('TaskForm', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('muestra controles accesibles y envía el título visible al guardar', async () => {
    const mockOnSubmit = createOnSubmitMock();
    await render(<TaskForm onSubmit={mockOnSubmit} />);

    const titleInput = screen.getByLabelText('Título de la tarea');
    const saveButton = screen.getByRole('button', { name: 'Guardar' });

    expect(titleInput).toBeVisible();
    expect(saveButton).toBeVisible();

    await fireEvent.changeText(titleInput, 'Mi nueva tarea');
    expect(titleInput).toHaveDisplayValue('Mi nueva tarea');

    await fireEvent.press(saveButton);

    expect(mockOnSubmit).toHaveBeenCalledWith('Mi nueva tarea');
  });

  it('no llama a onSubmit si el campo está vacío', async () => {
    const mockOnSubmit = createOnSubmitMock();
    await render(<TaskForm onSubmit={mockOnSubmit} />);

    await fireEvent.press(screen.getByRole('button', { name: 'Guardar' }));

    expect(mockOnSubmit).not.toHaveBeenCalled();
  });
});
