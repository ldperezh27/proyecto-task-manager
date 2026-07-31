import { act, renderHook } from '@testing-library/react-native';
import { useCreateTask } from '../../src/hooks/useCreateTask';
import { createTask } from '../../src/services/taskService';
import { Task } from '../../src/types';

// Se aísla createTask para controlar la resolución asíncrona sin depender del reloj ni de servicios.
jest.mock('../../src/services/taskService', () => ({
  createTask: jest.fn(),
}));

const mockCreateTask = jest.mocked(createTask);

const createdTask: Task = {
  id: 'task-fixed-id',
  title: 'Estudiar Jest',
  status: 'pending',
};

describe('useCreateTask', () => {
  beforeEach(() => {
    jest.clearAllMocks();
  });

  it('inicia con estado idle', async () => {
    const { result } = await renderHook(() => useCreateTask());

    expect(result.current.status).toBe('idle');
  });

  it('cambia de loading a success en el orden observable correcto', async () => {
    let resolveCreate!: (task: Task) => void;
    let submitPromise!: Promise<void>;
    mockCreateTask.mockImplementation(
      () =>
        new Promise<Task>((resolve) => {
          resolveCreate = resolve;
        })
    );
    const { result } = await renderHook(() => useCreateTask());

    await act(() => {
      submitPromise = result.current.submit('Estudiar Jest');
    });
    expect(result.current.status).toBe('loading');

    await act(async () => {
      resolveCreate(createdTask);
      await submitPromise;
    });
    expect(result.current.status).toBe('success');
  });

  it('envía el título exacto a createTask', async () => {
    mockCreateTask.mockResolvedValue(createdTask);
    const { result } = await renderHook(() => useCreateTask());

    await act(async () => {
      await result.current.submit('Estudiar Jest');
    });

    expect(mockCreateTask).toHaveBeenCalledWith('Estudiar Jest');
    expect(mockCreateTask).toHaveBeenCalledTimes(1);
  });

  it('cambia a error cuando createTask rechaza la operación', async () => {
    mockCreateTask.mockRejectedValue(new Error('Fallo controlado'));
    const { result } = await renderHook(() => useCreateTask());

    await act(async () => {
      await result.current.submit('Estudiar Jest');
    });

    expect(result.current.status).toBe('error');
  });
});
