**Video de demostración:** pendiente de grabación y de enlace de YouTube. Esta preparación local todavía no constituye la entrega final.

# Examen final: transferencia por DNS y mitigación

**Estudiante:** Axel Enrique Vasquez Peña  
**Matrícula:** 2024-2388  
**Institución:** Instituto Tecnológico de Las Américas (ITLA)  
**Fecha de documentación:** 11 de diciembre de 2026

## Propósito y alcance

Estudiar cómo un canal DNS permitido puede transportar un archivo de prueba y comprobar los controles necesarios para impedirlo. La práctica se realizó en un laboratorio aislado de GNS3, con equipos propios y datos ficticios. El servidor denominado externo pertenece a la red externa del laboratorio, no a Internet.

Se utilizó FortiGate VM64-KVM con FortiOS 7.0.9 build0444, un switch y tres máquinas Kali. La configuración del FortiGate se realizó por GUI.

## Topología y direccionamiento

![Topología capturada en GNS3](imagenes/topologia-gns3.png)

Esquema documental de Axel Enrique Vasquez Peña — 2024-2388, basado en la topología capturada:

```mermaid
flowchart TB
  A["Axel Enrique Vasquez Peña · 2024-2388"]
  K1["Kali 1 · PC usuario y cliente utilizado"] --- SW["SW-2388 · VLAN 1: 10.23.88.2"]
  K2["Kali 2 · equipo denominado cliente en la topología"] --- SW
  SW --- F["FortiGate · port1: 10.23.88.1/24 · port2: 10.88.23.1/24"]
  F --- K3["Kali 3 · DNS externo del laboratorio: 10.88.23.10/24"]
  A -. identifica este esquema .- SW
```

| Equipo/interfaz | Dirección | Evidencia y alcance |
|---|---|---|
| Kali 1, eth0 | 10.23.88.10/24 | Captura de direccionamiento; gateway 10.23.88.1 |
| FortiGate, port1 | 10.23.88.1/24 | Captura de interfaces; resolver autorizado |
| FortiGate, port2 | 10.88.23.1/24 | Captura de interfaces |
| Switch, VLAN 1 | 10.23.88.2 | Captura del switch; máscara no visible |
| Segundo equipo interno | 10.23.88.20/24 | Dirección visible; asociación con Kali 2 pendiente de confirmar |
| Kali 3, eth0 | 10.88.23.10/24 | Captura de direccionamiento; gateway 10.88.23.1 |
| Interfaz virtual del cliente | 192.168.77.2 | Confirmada durante la conexión en la conversación |
| Interfaz virtual del servidor | 192.168.77.1/24 | Confirmada durante la conexión en la conversación |

La topología original denomina a Kali 2 como cliente del túnel, pero el envío documentado se realizó desde Kali 1. Esa diferencia debe explicarse en la demostración. La captura original de GNS3 no muestra el nombre y matrícula del estudiante; el esquema documental anterior sí los identifica. Falta comprobar la identificación final de la topología y el hostname del FortiGate exigidos por el enunciado.

![Direccionamiento y conectividad de Kali 1](imagenes/kali1-direccionamiento.png)
![Interfaces del FortiGate](imagenes/fortigate-interfaces.png)
![Estado del switch SW-2388](imagenes/switch-vlan.png)
![Direccionamiento y conectividad de Kali 3](imagenes/kali3-direccionamiento.png)

## Antes del filtro del dominio del túnel

Las pruebas D1–D3 ya estaban realizadas antes de incorporar el filtro de `*.tunel.lab.test`:

| Prueba | Resultado observado |
|---|---|
| D1: `web.lab.test` mediante 10.23.88.1 | NOERROR; respuesta 10.88.23.10 |
| D2: `bloqueado.lab.test` mediante 10.23.88.1 | SERVFAIL; sin respuesta de dirección |
| D3: consulta directa de `web.lab.test` a 10.88.23.10 desde Kali 1 | Timeout; ningún servidor alcanzado |

![Resultados D1, D2 y D3](imagenes/pruebas-d1-d2-d3.png)

Estas pruebas no demostraban por sí solas que se impidiera una transferencia por el resolver autorizado. El túnel posterior utilizó precisamente ese resolver.

## Transferencia y evidencia

El cliente iodine de Kali 1 se comunicó con el resolver 10.23.88.1. FortiGate reenviaba las consultas de `lab.test` a Kali 3. Allí dnsmasq dirigía las de `tunel.lab.test` al servicio iodined local, que escuchaba en 127.0.0.1:5353. El cliente se utilizó con el modo UDP directo desactivado, para transportar el tráfico mediante consultas DNS.

Sobre la interfaz virtual se realizó una conexión TCP entre el cliente y 192.168.77.1:9000 para enviar `prueba.txt`. El receptor guardó `prueba_recibida.txt`. Los fragmentos de Python empleados se conservan en [scripts](scripts/README.md) como transcripción del procedimiento ejecutado en la conversación.

Contenido observado en ambos extremos:

```text
Prueba de seguridad DNS - Laboratorio 2388
```

SHA-256 observado tanto en el original como en el recibido:

```text
3a2671b5ed93ec0f1e6079b04e6270f2a292719b1c109b8e0116fa3c557f9cbf
```

![Contenido y hash del original](imagenes/original-hash.png)
![Contenido y hash del archivo recibido](imagenes/recibido-hash.png)

La coincidencia se verificó mediante las capturas de terminal. Los archivos de texto originales de ambas máquinas no están incluidos en este repositorio y no se han recreado a partir de la frase.

![Consultas y respuestas del túnel](imagenes/trafico-tunel.png)
![Registro de consulta permitida por FortiGate](imagenes/log-tunel-permitido.png)

El registro del FortiGate muestra tipo NULL, origen 10.23.88.10, destino 10.23.88.1, acción `pass`, mensaje `Domain is monitored` y perfil `DNS-FILTER-2388`.

La [captura PCAPNG](capturas/transferencia_dns_2388.pcapng) fue revisada con TShark: contiene 182 tramas, 84 paquetes DNS y una ráfaga en las tramas 70–83, alrededor del segundo 21, con nombres codificados bajo `tunel.lab.test`. Esa ráfaga es compatible con la transferencia descrita. No se reconstruyó el archivo desde el PCAP; la comprobación de integridad procede de los hashes mostrados en las terminales.

La [captura de consultas sintéticas](imagenes/consultas-sinteticas.png) es evidencia previa de análisis DNS y no se presenta como transferencia de archivos.

## Mitigación

| Control | Función | Evidencia |
|---|---|---|
| Resolver autorizado 10.23.88.1 | Centralizar las consultas e inspeccionarlas con DNS-FILTER-2388 | Perfil aplicado a port1 |
| BLOQUEO-DNS-DIRECTO | Denegar servicio DNS de port1 a port2 y registrar infracciones | Política DENY, log de denegación y D3 |
| Filtro wildcard `*.tunel.lab.test` | Aplicar Redirect to Block Portal a los subdominios utilizados por iodine | Captura de la entrada habilitada |

![Perfil aplicado al resolver de port1](imagenes/perfil-aplicado-resolver.png)
![Política de bloqueo de DNS directo](imagenes/politica-deny.png)
![Registro de denegación del DNS directo](imagenes/log-deny-directo.png)
![Filtro actualizado con el dominio del túnel](imagenes/filtro-tunel.png)

## Después del filtro: resultados y límites

![Respuestas Server failure para consultas del túnel](imagenes/tunel-servfail.png)
![Intento de envío posterior sin ruta disponible](imagenes/envio-posterior-sin-ruta.png)
![Intento posterior de conexión del cliente fallido](imagenes/cliente-posterior-fallido.png)

Se observaron respuestas SERVFAIL para subdominios de `tunel.lab.test`, un intento de envío que terminó con `Network is unreachable` y un intento posterior de conexión de iodine que terminó con `No suitable DNS query type found`.

Estos resultados son consistentes con la interrupción del túnel, pero la atribución completa al filtro continúa pendiente: no se ha revisado un registro de FortiGate que confirme el bloqueo de ese dominio durante el intento. El error de red por sí solo no demuestra el motivo. La captura del receptor posterior lo mostraba esperando; no consta su resultado final. Tampoco se verificó nuevamente la resolución legítima después de agregar el comodín. Las pruebas D1–D3 anteriores no sustituyen esta comprobación posterior.

## Archivos y trazabilidad

- `imagenes/`: copias de capturas revisadas, sin alterar su contenido.
- `capturas/`: PCAPNG del escenario de transferencia.
- `configuraciones/`: estado de los respaldos pendientes.
- `scripts/`: transcripciones de los fragmentos Python utilizados para el envío exitoso.
- `evidencias.csv`: correspondencia de nombres de origen, destinos y SHA-256 de las copias.

Los nombres originales de algunas imágenes incluyen «Imagen de ChatGPT»; se conservaron en el inventario como procedencia, sin inferir de ese nombre cómo se generó cada archivo. Las capturas son evidencia aportada por el estudiante; no constituyen una certificación independiente del entorno.

## Pendientes de entrega

1. Incorporar respaldos reales del FortiGate y del switch, revisados para retirar secretos de las copias publicables.
2. Completar la correlación del fallo posterior con los registros de bloqueo y verificar que la resolución legítima continúa funcionando.
3. Confirmar identificación y roles de la topología, incluido el hostname del FortiGate.
4. Grabar y subir a YouTube la demostración de máximo diez minutos, con fecha y hora, cara y voz; incorporar el enlace al inicio de este README.
5. Publicar el repositorio y crear `Axel_Enrique_Vasquez_Peña_2024-2388_EF.txt` con las URL reales del repositorio y del video, en líneas separadas.

El enunciado solo puntúa lo demostrado en vivo en el video. Este repositorio y sus capturas no sustituyen esa demostración.
