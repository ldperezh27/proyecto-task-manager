# Task Manager - entorno de pruebas móvil

Aplicación académica con React Native, Expo Router y TypeScript. La Actividad 1 configura y comprueba Jest, jest-expo, React Native Testing Library (RNTL) y MSW, y documenta una estrategia aplicada al código real.

## Requisitos

- Node.js 22.17.0, versión verificada y usada en CI.
- npm 11.11.1, versión verificada.
- Expo mediante npx; no requiere instalación global.
- Expo Go o emulador Android para validación móvil.
- macOS con Xcode para iOS; iOS no fue validado en Windows.
- Navegador moderno para el flujo web.

## Instalación

Desde la raíz del repositorio:

    npm install
    npx expo install --check
    npx expo-doctor

El archivo `.npmrc` usa `legacy-peer-deps=true` porque npm 11 intenta resolver el peer opcional `react-server-dom-webpack` de Expo Router, aunque este proyecto no usa Server Components. La compatibilidad real se valida con `expo install --check` y Expo Doctor.

No use npm audit fix --force automáticamente: la instalación con SDK 54 informó 13 vulnerabilidades moderadas transitivas y una corrección forzada puede alterar la matriz compatible de Expo.

## Ejecución con Expo

    npm start
    npm run android
    npm run ios
    npm run web

Los scripts android e ios usan Expo Go y Metro. Para compilación nativa local explícita:

    npm run android:native
    npm run ios:native

iOS requiere macOS. No se necesita expo run:android para usar Expo Go. Iniciar Metro no demuestra que la aplicación se visualizó en un dispositivo.

## Pruebas

    npx jest
    npm test
    npx jest --runInBand
    npm run test:coverage
    npx tsc --noEmit

Los scripts test y test:coverage ya contienen --runInBand. Con npm 11, repetir ese argumento después de -- puede producir una advertencia informativa; Jest continúa ejecutándose en serie.

## Cobertura

    npm run test:coverage

Jest exige un umbral global de 70 % para statements, branches, functions y lines. `coverage/` está ignorado por Git. La Actividad 2 exige incluir una copia del reporte generado dentro del ZIP académico, aunque no se publique en el repositorio.

## Actividad 2

La suite de la Actividad 2 conserva las pruebas válidas de la base y agrega trazabilidad explícita para funciones puras, hooks y componentes:

    npm test -- --runInBand
    npx jest --coverage --runInBand
    npx tsc --noEmit

Documentación:

- `docs/actividad-2/diagnostico-inicial.md`
- `docs/actividad-2/matriz-pruebas.md`
- `docs/actividad-2/reporte-resultados.md`
- `docs/actividad-2/decisiones-diseno.md`

La entrega final se genera en `entrega-actividad-2/` y en `Actividad-2-Suite-Pruebas-Task-Manager.zip`. La copia entregable incluye `coverage/`, pero excluye `node_modules`, `.git`, `.expo`, cachés, temporales y archivos de entorno.

## Convención de pruebas

Se conserva la convención centralizada **__tests__/**. Los 11 archivos existentes permanecen organizados por categoría.

    __tests__/
    ├─ accessibility/
    ├─ components/
    ├─ contract/
    ├─ hooks/
    ├─ integration/
    ├─ utils/
    └─ setup.test.ts

- Lógica pura: Nombre.test.ts.
- Componentes y pantallas: Nombre.test.tsx.
- Mocks de red compartidos: src/mocks.
- E2E futuro: .maestro.
- Fixtures futuros: __tests__/fixtures, solo cuando exista contenido real.

Las pruebas de interfaz priorizan getByRole, getByLabelText, getByText y getByPlaceholderText. testID se usa solo si no hay alternativa semántica.

## Estructura relevante

    app/                  rutas de Expo Router
    src/components/       TaskForm, TaskCard y TaskList
    src/hooks/            estado y creación
    src/services/         servicio de tareas
    src/utils/            validación y filtrado
    src/mocks/            servidor y handlers MSW
    __tests__/            suites Jest y RNTL
    .maestro/             E2E no validado en esta actividad
    docs/                 mapa, checklist y guías
    entrega/              PDF y evidencias
    scripts/              PDF y preparación segura

## Documentación

- docs/mapa-estrategia-pruebas.md: versión técnica.
- docs/mapa-estrategia-pruebas-academico.md: fuente condensada del PDF.
- docs/guia-generacion-pdf.md: regeneración e inspección.
- docs/evidencias-requeridas.md: capturas manuales.
- docs/checklist-actividad-1.md: trazabilidad.
- entrega/mapa-estrategia-pruebas.pdf: documento académico.

## Evidencias manuales

El estudiante debe capturar instalación, Jest con PASS, estructura de carpetas y Metro iniciado. No se incluyen capturas fabricadas. Consulte docs/evidencias-requeridas.md y guarde las imágenes reales en entrega/evidencias antes del ZIP.

## Limitaciones reales

- createTask genera la tarea localmente; no hay backend ni persistencia.
- fetchTasks apunta a una URL de ejemplo y se valida con MSW.
- No hay edición, notificaciones ni cambio interactivo de estado.
- Los flujos Maestro existen, pero no se ejecutaron en dispositivo.
- Android e iOS requieren validación manual; iOS no puede validarse localmente en Windows.
- npm install reporta advertencias de auditoría transitivas; no se aplicaron cambios forzados.
- Los datos personales del PDF permanecen como marcadores.

## Entrega

No genere todavía actividad1_NombreApellido.zip. Complete datos, regenere y revise el PDF, ejecute pruebas, tome capturas y luego use scripts/prepare-submission.ps1. El script crea una copia temporal y excluye node_modules, .git, .expo, coverage, archivos .env, cachés y temporales.
