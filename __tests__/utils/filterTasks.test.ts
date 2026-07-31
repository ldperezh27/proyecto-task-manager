import { filterTasksByStatus } from '../../src/utils/filterTasks';
import { Task } from '../../src/types';

const mockTasks: Task[] = [
  { id: '1', title: 'Comprar leche', status: 'pending' },
  { id: '2', title: 'Estudiar React Native', status: 'completed' },
  { id: '3', title: 'Hacer ejercicio', status: 'pending' },
  { id: '4', title: 'Leer documentación de Jest', status: 'completed' },
];

describe('filterTasksByStatus', () => {
  it('devuelve solo las tareas con el estado indicado', () => {
    const result = filterTasksByStatus(mockTasks, 'completed');

    expect(result).toEqual([mockTasks[1], mockTasks[3]]);
    expect(result.map((task) => task.title)).toContain('Estudiar React Native');
  });

  it('devuelve un arreglo vacío cuando no hay coincidencias', () => {
    const result = filterTasksByStatus(mockTasks, 'archived');

    expect(result).toEqual([]);
  });

  it('devuelve un arreglo vacío cuando la colección de entrada está vacía', () => {
    const result = filterTasksByStatus([], 'pending');

    expect(result).toEqual([]);
  });

  it('devuelve la colección original cuando el estado es "all"', () => {
    const result = filterTasksByStatus(mockTasks, 'all');

    expect(result).toBe(mockTasks);
  });

  it('lanza un error cuando el estado es inválido', () => {
    // @ts-expect-error probando entrada inválida en runtime
    expect(() => filterTasksByStatus(mockTasks, 'invalido')).toThrow(
      'Estado inválido: invalido'
    );
  });
});
