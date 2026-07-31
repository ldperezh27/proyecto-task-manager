import { renderHook, act } from '@testing-library/react-native';
import { useTaskList } from '../../src/hooks/useTaskList';

describe('useTaskList', () => {
  afterEach(() => {
    jest.restoreAllMocks();
  });

  it('inicia con una lista vacía por defecto', async () => {
    const { result } = await renderHook(() => useTaskList());
    expect(result.current.tasks).toEqual([]);
    expect(result.current.taskCount).toBe(0);
    expect(result.current.error).toBeNull();
  });

  it('agrega una tarea normalizada con un identificador estable', async () => {
    // Se aísla el reloj porque el identificador depende de Date.now y debe ser determinista.
    jest.spyOn(Date, 'now').mockReturnValue(1700000000000);
    const { result } = await renderHook(() => useTaskList());

    await act(() => {
      result.current.addTask('  Nueva tarea  ');
    });

    expect(result.current.tasks).toEqual([
      {
        id: '1700000000000',
        title: 'Nueva tarea',
        status: 'pending',
      },
    ]);
    expect(result.current.error).toBeNull();
  });

  it('establece un error cuando el título está vacío', async () => {
    const { result } = await renderHook(() => useTaskList());
    await act(() => {
      result.current.addTask('');
    });
    expect(result.current.tasks).toHaveLength(0);
    expect(result.current.error).toBe('El título no puede estar vacío');
  });

  it('limpia el error al agregar una tarea válida después de un error', async () => {
    const { result } = await renderHook(() => useTaskList());
    await act(() => {
      result.current.addTask('');
    });
    expect(result.current.error).not.toBeNull();

    await act(() => {
      result.current.addTask('Tarea válida');
    });
    expect(result.current.error).toBeNull();
    expect(result.current.tasks).toHaveLength(1);
  });

  it('elimina una tarea por su id', async () => {
    const initialTasks = [
      { id: '1', title: 'Tarea 1', status: 'pending' as const },
      { id: '2', title: 'Tarea 2', status: 'completed' as const },
    ];
    const { result } = await renderHook(() => useTaskList(initialTasks));
    await act(() => {
      result.current.removeTask('1');
    });
    expect(result.current.tasks).toHaveLength(1);
    expect(result.current.tasks[0].id).toBe('2');
  });
});
