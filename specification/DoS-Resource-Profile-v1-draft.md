# VERIDAGMA DoS Resource Profile v1 — Draft

**Estado:** borrador experimental de seguridad. No es una garantía contra toda denegación de servicio ni una norma publicada.

Este perfil establece límites comunes para el parser Python, el parser TypeScript, la CLI y la interfaz local. Los límites se aplican antes de la verificación matemática siempre que sea posible.

## Límites de entrada

| Recurso | Límite |
|---|---:|
| Tamaño de cada archivo JSON / `.povp` | 8 MiB |
| Tamaño agregado por operación con varios archivos | 16 MiB |
| Profundidad JSON | 32 niveles |
| Elementos por array | 250.000 |
| Campos por objeto | 64 |
| Nodos JSON (incluye claves) | 1.500.000 |
| Magnitud absoluta de enteros del formato | menor que 10³⁰ |

Los parsers rechazan duplicados, flotantes, constantes no finitas, UTF-8 inválido, sustitutos Unicode no emparejados, datos finales sobrantes y estructuras que excedan estos límites. Python realiza un preescaneo de tokens y tamaños de contenedores antes de materializar objetos JSON. TypeScript aplica los límites durante el parseo.

## Límites matemáticos y de descompresión

Se conservan los límites del protocolo PoVP v2: hasta 5.000 variables, 10.000 restricciones y 200.000 términos dispersos; límites específicos para árboles de ramificación, cortes, enumeración y pesos. Los flujos comprimidos deben ser completos, sin bytes sobrantes, con checksum válido, CMF=0x78 (ventana de 32 KiB), sin diccionario preestablecido y una salida declarada de hasta 8 MiB. La restricción de ventana evita divergencias entre zlib nativo y el decodificador web; puede rechazar flujos válidos con ventanas menores. No cambia la matemática ni los dominios de firma. Los pesos agregados de una prueba de ramificación comprimida se limitan a 400.000; los de una prueba de ramificación sin comprimir, a 100.000.

La programación dinámica incorpora además un máximo de valor total de 1.000.000 (hasta 1.000.001 posiciones de tabla incluyendo el cero), además del límite de trabajo de 5.000.000. Esto puede rechazar pruebas DP que eran admisibles con el límite de trabajo anterior pero que requerían una tabla excesivamente grande.

## Límites de ejecución

- La interfaz local ejecuta la verificación en un Web Worker cancelable y finaliza el trabajo al alcanzar 90 segundos.
- La interfaz comprueba el tamaño agregado de los archivos antes de leerlos y transfiere los `ArrayBuffer` al Worker para evitar una copia adicional.
- Las CLIs limitan el tamaño agregado de sus archivos de entrada, incluidas las claves PEM al empaquetar. Solo leen archivos regulares; se comprueba el tamaño real durante la lectura. Las APIs TypeScript que reciben bytes también aplican el presupuesto agregado.
- Los algoritmos conservan sus presupuestos de trabajo deterministas y límites de nodos ya definidos en PoVP v2.

**Importante:** el límite de 90 segundos pertenece a la interfaz de navegador. Las bibliotecas Python y las CLIs Node/Python directas no incorporan un watchdog de proceso. El lanzador opcional `verify-limited.py` para Linux aplica 90 s de tiempo de pared, 60 s de CPU, 1,5 GiB de espacio de direcciones, 64 descriptores, 8 MiB por archivo de salida y desactiva core dumps; Node usa además un heap antiguo máximo de 384 MiB. Los límites pueden abortar entradas legítimas y no constituyen aislamiento de permisos ni de red. Un servicio que acepte archivos de terceros debe ejecutar la verificación en procesos aislados con límites del sistema operativo para CPU, memoria, tiempo, descriptores y concurrencia. No debe ejecutar el verificador en el proceso principal de un servidor multiusuario.

## Compatibilidad y alcance

Los certificados dentro de los nuevos límites conservan su semántica matemática y criptográfica. Algunos documentos previamente aceptables pueden rechazarse si exceden el nuevo presupuesto estructural o de DP; ese rechazo es intencional y debe documentarse como `RESOURCE_LIMIT`, no como falsedad matemática.

Este perfil no sustituye fuzzing continuo, pruebas de navegador real, revisión de dependencias, auditoría externa ni una evaluación formal de complejidad. No se ha desplegado ni publicado.
