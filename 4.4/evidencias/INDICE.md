## Evidencia añadida

| Archivo | Contenido |
|---|---|
| `00-local-health-ready.txt` | Respuestas locales anteriores al Docker Compose. |
| `01-normal-health-ready.txt`, `02-normal-correlated-logs.txt` | Códigos y logs correlacionados en normalidad. |
| `04-balance-before.txt` | Diez llamadas de balanceo previas a una caída. |
| `05`–`08` | Respuestas, estado y logs al detener PostgreSQL. |
| `09`–`10` | Respuestas y logs tras recuperar PostgreSQL. |
| `11`–`13` | Respuestas, logs y estado al detener/recuperar api-8002. |
| `14`–`15` | Diez solicitudes balanceadas tras la recuperación. |
| `diagnostico-inicial/` | Salidas tempranas de diagnóstico y ajuste del timeout; no representan el estado final. |

El informe resume los códigos, tiempos e instancias observados y explica la correlación de los registros.
