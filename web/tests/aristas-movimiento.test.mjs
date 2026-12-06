import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import Module from 'node:module';
import { fileURLToPath } from 'node:url';
import ts from 'typescript';

const ruta = new URL('../src/lib/movimientoAristas.ts', import.meta.url);
const nombreArchivo = fileURLToPath(ruta);
const modulo = new Module(nombreArchivo);
modulo._compile(ts.transpileModule(fs.readFileSync(ruta, 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
}).outputText, nombreArchivo);
const { registrarAristas, reproducirAristas, tiempoDeArista, proximaPasadaArista } = modulo.exports;

const nodos = () => ['a', 'b', 'c', 'd'].map(id => ({ id, agente: `agente_${id}`, estado: 'pendiente' }));
const aristas = [
  { origen: 'a', destino: 'b', activa: true },
  { origen: 'c', destino: 'd', activa: true },
];
const trabajo = (id = 'revision-1') => ({ id, nodo: 'b', agente: 'agente_b', estado: 'trabajando',
  tarea: 'Leyendo', actualizado: '2026-12-06T12:00:00Z' });

test('las pasadas mantienen cinco segundos entre inicios y no se aceleran con las consultas', () => {
  assert.equal(proximaPasadaArista(1000, 1000), 5000);
  assert.equal(proximaPasadaArista(1000, 1800), 4200);
  assert.equal(proximaPasadaArista(1000, 5999), 1);
  assert.equal(proximaPasadaArista(1000, 6000), 5000);
  assert.equal(proximaPasadaArista(1000, 6010), 4990);
});

test('un navegador retrasado salta los intervalos vencidos y conserva la pausa', () => {
  assert.equal(proximaPasadaArista(1000, 17200), 3800);
  assert.equal(proximaPasadaArista(1000, 21000), 5000);
});

test('una conexión remontada continúa su pasada y permanece quieta cuando ya terminó', () => {
  assert.deepEqual(tiempoDeArista(1000, 200, 1000), { retraso: 200, restante: 1000 });
  assert.deepEqual(tiempoDeArista(1000, 200, 1500), { retraso: -300, restante: 500 });
  assert.equal(tiempoDeArista(1000, 200, 2000), null);
  assert.equal(tiempoDeArista(1000, 200, 10000), null);
});

test('las consultas sin cambios conservan las conexiones y su instante de dibujo', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [], 100);
  let registro = inicial;
  for (let i = 1; i <= 20; i++) registro = registrarAristas(registro, nodos(), [...aristas], [], 100 + i * 800);
  assert.equal(registro, inicial);
  assert.equal(registro.eventos['a>b'].inicio, 100);
});

test('un trabajo nuevo anima solo las conexiones que llegan al agente activado', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [], 0);
  const actual = registrarAristas(inicial, nodos(), aristas, [trabajo()], 5000);
  assert.equal(actual.eventos['a>b'].version, 1);
  assert.equal(actual.eventos['a>b'].inicio, 5000);
  assert.equal(actual.eventos['a>b'].escalonada, false);
  assert.equal(actual.eventos['c>d'], inicial.eventos['c>d']);
});

test('el progreso, los latidos y la finalización del mismo trabajo no repiten la animación', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [trabajo()], 0);
  for (const estado of ['trabajando', 'listo']) {
    const actual = registrarAristas(inicial, nodos(), aristas,
      [{ ...trabajo(), estado, tarea: 'Otra etapa', actualizado: '2026-12-06T12:02:00Z' }], 5000);
    assert.equal(actual, inicial);
  }
});

test('el orquestador y el historial limitado no hacen reaparecer el mismo trabajo', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [trabajo()], 0);
  const orquestador = { ...trabajo('coordinacion'), agente: 'agente_orquestador' };
  assert.equal(registrarAristas(inicial, nodos(), aristas, [orquestador, trabajo()], 1000), inicial);
  assert.equal(registrarAristas(inicial, nodos(), aristas, [], 5000), inicial);
  assert.equal(registrarAristas(inicial, nodos(), aristas, [trabajo()], 6000), inicial);
});

test('un trabajo posterior del mismo agente sí produce una nueva pasada', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [trabajo()], 0);
  const actual = registrarAristas(inicial, nodos(), aristas, [trabajo('revision-2')], 5000);
  assert.equal(actual.eventos['a>b'].version, 1);
});

test('la llegada de documentos y su orden se distinguen de una nueva redacción del informe', () => {
  const ns = nodos();
  ns[1].investigacion = { documentos_revisados: ['doc-1', 'doc-2'], fecha: 'antes' };
  const inicial = registrarAristas(undefined, ns, aristas, [], 0);
  ns[1].investigacion = { documentos_revisados: ['doc-2', 'doc-1'], fecha: 'después' };
  assert.equal(registrarAristas(inicial, ns, aristas, [], 5000), inicial);
  ns[1].investigacion.documentos_revisados.push('doc-3');
  const actual = registrarAristas(inicial, ns, aristas, [], 6000);
  assert.equal(actual.eventos['a>b'].version, 1);
  assert.equal(actual.eventos['c>d'], inicial.eventos['c>d']);
});

test('un permiso aprobado anima sus conexiones sin afectar a las otras ramas', () => {
  const ns = nodos();
  const inicial = registrarAristas(undefined, ns, aristas, [], 0);
  ns[0].estado = 'aprobado';
  const actual = registrarAristas(inicial, ns, aristas, [], 5000);
  assert.equal(actual.eventos['a>b'].version, 1);
  assert.equal(actual.eventos['c>d'], inicial.eventos['c>d']);
});

test('reproducir es una acción explícita y no borra la memoria de los trabajos', () => {
  const inicial = registrarAristas(undefined, nodos(), aristas, [trabajo()], 0);
  const repetido = reproducirAristas(inicial, 10000);
  assert.equal(repetido.trabajos, inicial.trabajos);
  assert.ok(Object.values(repetido.eventos).every(e => e.version === 1 && e.inicio === 10000 && e.escalonada));
  assert.equal(registrarAristas(repetido, nodos(), aristas, [trabajo()], 11000), repetido);
});
