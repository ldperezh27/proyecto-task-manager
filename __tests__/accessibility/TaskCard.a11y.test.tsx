import React from 'react';
import { render, screen } from '@testing-library/react-native';
import { TaskCard } from '../../src/components/TaskCard';

const mockTask = {
  id: '1',
  title: 'Estudiar accesibilidad',
  status: 'pending' as const,
};

// Se aísla la eliminación porque estas pruebas solo evalúan la semántica accesible.
const mockOnDelete = jest.fn();

describe('TaskCard - Accesibilidad', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('el botón de eliminar tiene un accessibilityLabel descriptivo', async () => {
    await render(<TaskCard task={mockTask} onDelete={mockOnDelete} />);
    const deleteButton = screen.getByLabelText('Eliminar tarea Estudiar accesibilidad');
    expect(deleteButton).toBeTruthy();
  });

  it('el contenedor de la tarea tiene el rol correcto', async () => {
    await render(<TaskCard task={mockTask} onDelete={mockOnDelete} />);
    const card = screen.getByRole('button');
    expect(card).toBeTruthy();
  });

  it('el estado de la tarea es anunciado al lector de pantalla', async () => {
    await render(<TaskCard task={mockTask} onDelete={mockOnDelete} />);
    expect(screen.getByText('○ Pendiente')).toBeTruthy();
  });
});
