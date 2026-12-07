# Práctica 3.1 · Infraestructura de comunicación asíncrona

La implementación que corresponde a la guía **individual** de IS-803, con productor, cola persistente, consumidor Laravel, correlación, colección Postman, comparación y diagrama, está documentada en [README_ASINCRONA.md](README_ASINCRONA.md). Importa `postman/Practica-3.1-Asincrona-ILIA.postman_collection.json` y consulta el diagrama en `docs/flujo-asincrono.mmd`.

La carpeta `app/` que sigue contiene la primera actividad grupal del mismo tema sobre estado compartido. Es una actividad distinta; no representa la implementación asíncrona solicitada para esta práctica individual.

---

# Práctica grupal: gestión de estado y actualización en tiempo real

**Proyecto:** ILIA · gestor de solicitudes académicas  
**Integrante documentado:** Carlos Chile  
**Otros integrantes del grupo:** completar antes de entregar, según la lista oficial del equipo  
**Repositorio:** [Integración e implementación de software · práctica 3.1](https://github.com/CarlosJChileS/Integracion-e-implementacion-de-software/tree/main/3.1)

## Objetivo

Comprobar que la lista de solicitudes y un resumen en otro componente consumen el mismo estado React y se actualizan inmediatamente, sin recargar la pantalla. La demostración es local y en memoria. No comunica cambios a otros teléfonos.

## Preparación y ejecución

Requisitos: Node.js LTS y npm. Extrae el paquete, abre una terminal en `app` y ejecuta:

```powershell
npm install
npx expo start
```

Escanea el QR con Expo Go o abre la versión web:

```powershell
npx expo start --web
```

## Procedimiento de implementación

1. `app/src/context/SolicitudesContext.jsx` crea el contexto. `SolicitudesProvider` inicia dos solicitudes y expone `solicitudes`, `agregarSolicitud` y `marcarCompletada`.
2. `app/App.js` envuelve toda la pantalla con `SolicitudesProvider`.
3. `FormularioSolicitud` consume `agregarSolicitud` con `useSolicitudes()` y añade una solicitud validada.
4. `ResumenSolicitudes` y `ListaSolicitudes` usan el mismo hook. El resumen cuenta total y pendientes; la lista muestra el texto y permite marcar como completada.
5. Al agregar o completar, `setSolicitudes` actualiza el estado de React. Los dos componentes consumidores se vuelven a renderizar en el mismo dispositivo, sin refrescar.

### Provider

```jsx
const [solicitudes, setSolicitudes] = useState(solicitudesIniciales);
const agregarSolicitud = (texto) => {
  const nuevaSolicitud = createSolicitud(texto);
  if (!nuevaSolicitud) return false;
  setSolicitudes((actuales) => [...actuales, nuevaSolicitud]);
  return true;
};
```

## Demostración y verificación

1. Abre la aplicación. El resumen muestra dos solicitudes y dos pendientes.
2. Escribe `Comprobar documentos de ingreso` y pulsa **Agregar solicitud**. Aparece la tercera fila; total y pendientes cambian a 3 sin recargar.
3. Pulsa **Listo** en la primera solicitud. La fila cambia a completada y pendientes baja a 2.
4. Ejecuta `npm test` desde `app`: se validan entradas, creación de solicitudes y conteo de pendientes.

## Estado local y sincronización entre dispositivos

`useState` mantiene los datos en memoria dentro de esta ejecución de la aplicación. El contexto comparte ese estado entre sus componentes descendientes. Si se cierra la app, las nuevas solicitudes se pierden; otra instalación no recibe cambios. Para sincronizar dispositivos hace falta persistencia en un backend y un mecanismo de comunicación compartido, como WebSockets o eventos en tiempo real. Esta práctica no implementa esa comunicación.

## Ejercicio para los compañeros

Añadan un contador de pendientes y un botón para completar una solicitud. Al pulsar el botón, verifiquen que cambian tanto el estado visible de la fila como el contador de pendientes.

## Exposición de 25 minutos

| Tiempo | Actividad |
|---|---|
| 5 min | Presentar el problema, estado, Context, `useState`, `useContext` y la diferencia entre estado local y sincronización entre dispositivos. |
| 10 min | Ejecutar la app, revisar el provider y agregar una solicitud mientras se observan lista y resumen. |
| 7 min | Guiar el ejercicio de completar una solicitud y observar la disminución de pendientes. |
| 3 min | Comprobar el resultado y responder preguntas sobre memoria local y otros dispositivos. |

## Evidencias incluidas

- `evidencias/antes.png`: pantalla inicial.
- `evidencias/despues-agregar.png`: solicitud agregada y contadores actualizados.
- `evidencias/despues-completar.png`: fila completada y pendientes actualizado.
- `evidencias/provider.png`: código del provider compartido.
- `Evidencias_Practica_3_1.pdf`: informe con procedimiento, explicación, capturas y enlace de repositorio.

## Materiales de Moodle

La guía vincula esta actividad con `Guia_Consulta_Grupal_Tema_3_1_Gestion_Estado`, `Práctica 3.1 · Gestor de estado en la aplicación` y `Autónomo 3.1 · Beneficios de la gestión de estado`.
