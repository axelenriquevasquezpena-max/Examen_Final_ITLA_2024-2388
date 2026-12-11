# Fragmentos utilizados en el laboratorio

`enviar_prueba.py` y `recibir_prueba.py` son transcripciones de los fragmentos Python ejecutados interactivamente durante el envío exitoso documentado en la conversación. No son archivos recuperados de las máquinas. Se incluyen para documentar lo utilizado, no como evidencia de una nueva ejecución.

Estos fragmentos utilizan una conexión TCP sobre las interfaces virtuales del túnel previamente establecido en el laboratorio. El transporte DNS lo proporcionó iodine. No configuran el FortiGate ni el túnel. El receptor crea el archivo en modo exclusivo y falla si el nombre ya existe.
