# Calculadora de subredes IPv4

Texto listo para copiar al informe. Está escrito sobre el programa de esta carpeta.

## 1. Descripción general

El programa calcula subredes IPv4 desde la consola, sin la librería `ipaddress` ni módulos externos. Toda la lógica usa enteros, potencias de 2, listas, diccionarios y cadenas.

Una dirección IPv4 son 32 bits, escritos como cuatro octetos de 0 a 255. El programa convierte esos cuatro números en un solo entero: cada octeto vale 256 veces más que el de su derecha. Con la dirección hecha un número, la dirección siguiente es sumar 1 y un bloque de tamaño T termina T - 1 direcciones después de donde empieza.

La máscara se obtiene del prefijo. Si el prefijo vale p, quedan h = 32 - p bits de host. La máscara tiene los p bits de la izquierda en 1 y los h de la derecha en 0. En decimal eso es (2^32 - 1) - (2^h - 1). La dirección de red se obtiene apagando los bits de host: se resta el residuo de dividir la IP entre el tamaño del bloque, 2^h. El broadcast es la última dirección del bloque: red + 2^h - 1. Los hosts útiles son 2^h - 2, porque la primera dirección queda reservada a la red y la última al broadcast.

El programa abre una interfaz en el navegador (`python main.py`). El cálculo no se hace en la página: el navegador envía los datos y Python responde el plan. La consola del mismo trabajo sigue disponible con `python main.py --consola`, por si el informe también pide capturas de texto.

## 2. Parte 1. FLSM (máscara de longitud fija)

FLSM (Fixed Length Subnet Mask) parte la red en subredes del mismo tamaño. Todas usan la misma máscara.

### Entrada y validación

1. Se pide una IPv4 en formato decimal punteado. Tiene que traer exactamente cuatro octetos, cada uno entero y entre 0 y 255. Si falta un octeto, sobra uno, hay letras o un octeto pasa de 255, se muestra el error y se vuelve a pedir.
2. El primer octeto define la clase y, con ella, la máscara de partida:
   - Clase A: 1 a 126, máscara /8 (255.0.0.0).
   - Clase B: 128 a 191, máscara /16 (255.255.0.0).
   - Clase C: 192 a 223, máscara /24 (255.255.255.0).
3. Se rechazan y se vuelven a pedir las direcciones que este ejercicio no subdivide: 0.x.x.x (reservada), 127.x.x.x (loopback), clase D de 224 a 239 (multicast) y clase E de 240 a 255 (experimental). El 127 no entra en la clase A: entre 126 y 128 hay un hueco a propósito.
4. Se pide la cantidad de subredes. Solo se acepta un entero de 4 a 8. Decimales, letras y valores fuera de ese rango se rechazan.

Si la IP escrita no es la dirección de red de su clase, el programa avisa y usa la red. Por ejemplo, 172.16.5.10 es clase B, así que la red base pasa a ser 172.16.0.0/16. 192.168.10.15, clase C, pasa a 192.168.10.0/24.

### Cálculo

Sea N la cantidad pedida.

1. Bits prestados. Se busca el menor n tal que 2^n >= N. Un bloque de subredes tiene que medir una potencia de 2 para que la máscara siga siendo una raya de unos seguida de ceros. Por eso 4 subredes piden 2 bits (2^2 = 4) y 5, 6, 7 u 8 subredes piden 3 bits (2^3 = 8). No se pueden crear exactamente 5 subredes iguales.
2. Nuevo prefijo. Se suma n al prefijo de la clase. Una clase C con 4 subredes pasa de /24 a /26. Una clase C con 5 subredes pasa de /24 a /27.
3. Máscara nueva. Se muestra en decimal y en /CIDR, y también en binario. Los bits que pasan de 0 a 1 son los que se prestaron de la parte de host a la parte de red.
4. Hosts útiles. h = 32 - prefijo nuevo. Hosts útiles = 2^h - 2.
5. Salto. Cada subred ocupa 2^h direcciones. La subred número k empieza en red_base + k * 2^h.

Dentro de cada bloque la primera dirección es la red, la siguiente es la primera IP utilizable, la penúltima es la última IP utilizable y la última es el broadcast.

Como 5, 6 y 7 se redondean a 8, la tabla marca como Asignada solo las N primeras y como Disponible las que FLSM crea de más. Esas direcciones existen y no deben usarse encima de las demás: simplemente no hacían falta para el pedido. Con 4 u 8 subredes, 2^n coincide con lo pedido y todas quedan Asignada.

Con el tope de 8 subredes se prestan como máximo 3 bits. La clase más justa es la C: de /24 pasa a lo sumo a /27 y conserva 5 bits de host, así que siempre hay hosts útiles.

### Ejemplo comprobado

Red 192.168.1.0, clase C, 4 subredes.

- 2^2 = 4, así que se prestan 2 bits.
- Nuevo prefijo: /26. Máscara: 255.255.255.192.
- Hosts útiles: 2^6 - 2 = 62. Salto: 64 direcciones.

| Número | Red | Primera útil | Última útil | Broadcast |
| --- | --- | --- | --- | --- |
| 1 | 192.168.1.0 | 192.168.1.1 | 192.168.1.62 | 192.168.1.63 |
| 2 | 192.168.1.64 | 192.168.1.65 | 192.168.1.126 | 192.168.1.127 |
| 3 | 192.168.1.128 | 192.168.1.129 | 192.168.1.190 | 192.168.1.191 |
| 4 | 192.168.1.192 | 192.168.1.193 | 192.168.1.254 | 192.168.1.255 |

## 3. Parte 2. VLSM (máscara de longitud variable)

VLSM (Variable Length Subnet Mask) no parte la red en trozos iguales. A cada subred se le da el bloque más pequeño que alcanza para los hosts pedidos. Así se desperdician menos direcciones que con FLSM cuando los grupos son de tamaños distintos.

### Entrada y validación

1. Se pide la red base en notación CIDR, por ejemplo 192.168.10.0/24. CIDR (Classless Inter-Domain Routing) indica, con el número de después de la barra, cuántos bits identifican a la red.
2. La IP tiene que ser válida, el prefijo un entero de 0 a 30 y la dirección tiene que ser la red de ese prefijo, no una IP de host. Si se escribe 192.168.10.5/24, el programa indica que la red correcta es 192.168.10.0/24.
3. Se rechazan /31 y /32. Con la fórmula del curso, 2^h - 2, un /31 deja 0 hosts útiles y un /32 no cubre ni la red y el broadcast.
4. La red base tiene que ser clase A, B o C. Loopback, multicast, clase E y 0.x.x.x se rechazan con el mismo criterio de la Parte 1. El prefijo sí puede ser distinto del de la clase: 10.1.0.0/24 es válido.
5. De cada subred se pide un nombre no vacío y que no se repita, y una cantidad entera de hosts mayor que 0.

### Cálculo

1. Orden. Los pedidos se ordenan de mayor a menor cantidad de hosts. Si dos piden lo mismo, se conserva el orden en que se escribieron. El orden importa: un bloque de 64 direcciones solo puede empezar en una dirección múltiplo de 64. Si se asignara primero un bloque chico, el grande podría caer desalineado y esa dirección no sería una red válida para su máscara.
2. Prefijo óptimo de cada subred. Se busca el menor h tal que 2^h - 2 >= hosts solicitados. En la práctica se suman 2 (red y broadcast) y se sube a la potencia de 2 siguiente. El prefijo queda en 32 - h.
   - 28 hosts: 2^4 - 2 = 14 no alcanza; 2^5 - 2 = 30 sí. h = 5, prefijo /27, bloque de 32.
   - 6 hosts: 2^2 - 2 = 2 no alcanza; 2^3 - 2 = 6 sí. h = 3, prefijo /29, bloque de 8.
3. Capacidad. Se suman los tamaños ya redondeados, no solo hosts + 2. Esos dos valores no coinciden: 28 hosts necesitan 30 direcciones, pero el bloque válido mide 32. Si se sumaran 30, un plan podría parecer que cabe y después no entrar. Si la suma supera 2^(32 - prefijo de la base), no se asigna ninguna dirección y se puede volver a cargar los datos.
4. Asignación. El primer bloque empieza en la red base. El siguiente empieza en el broadcast anterior + 1. Antes de aceptar un bloque se comprueba que su dirección sea múltiplo de su tamaño y que no se pase del broadcast de la red base.
5. Solape. Al final se compara cada par de rangos. Dos bloques se pisan si cada uno empieza antes de que el otro termine. Con este orden de asignación esa comprobación tiene que dar limpia.

### Resumen

El cierre muestra las tres cantidades del enunciado: direcciones totales del bloque, direcciones asignadas y direcciones libres. Además separa, dentro de lo asignado, lo reservado a red y broadcast, los hosts que sí se pueden usar y el sobrante interno. Ese sobrante (por ejemplo, pedir 28 y recibir 30) no se puede prestar a otra subred: el bloque ya quedó cerrado con su máscara. El espacio libre de verdad queda al final, en un solo tramo, porque entre bloques no se abren huecos.

### Ejemplo comprobado

Red base 192.168.10.0/24 (256 direcciones). Pedidos: Ventas 28 hosts y Soporte 6 hosts. Aunque se escriban al revés, Ventas queda primera por ser más grande.

| Subred | Pedidos | Disponibles | Red | Máscara | Primera útil | Última útil | Broadcast |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ventas | 28 | 30 | 192.168.10.0/27 | 255.255.255.224 | 192.168.10.1 | 192.168.10.30 | 192.168.10.31 |
| Soporte | 6 | 6 | 192.168.10.32/29 | 255.255.255.248 | 192.168.10.33 | 192.168.10.38 | 192.168.10.39 |

Suma de bloques: 32 + 8 = 40, y 40 <= 256. Asignadas: 40. Libres: 216, desde 192.168.10.40 hasta 192.168.10.255. Sobrante interno: 2 hosts (los dos de más que recibió Ventas).

## 4. Guía de capturas

La interfaz principal es la del navegador: `python main.py`. Los mismos datos de abajo se escriben en el formulario. El botón «Cargar ejemplo» deja listo el caso de clase C con 4 subredes, o el de Ventas y Soporte, según la pestaña activa.

Para las capturas de consola, usar `python main.py --consola`, con la ventana ancha (la tabla ocupa poco más de 110 caracteres). En cada caso, escribir exactamente estos datos y pulsar Enter después de cada línea.

### Captura 1. Menú

Abrir el programa y capturar el menú antes de elegir opción. Sirve como interfaz de entrada general.

### Captura 2. FLSM, error de validación

Opción `1` y luego, de a una:

```text
127.0.0.1
192.168.10.256
3
```

`127.0.0.1` muestra el rechazo de loopback. `192.168.10.256` muestra el rechazo de formato (octeto fuera de 0 a 255). `3` es una cantidad de subredes menor que 4. Después se puede cortar con una IP válida o volver atrás según cómo se arme la figura. Para cerrar esta prueba y seguir, conviene completar con una corrida válida (captura 3) en la misma ejecución.

Otras pruebas útiles, si hace falta una segunda figura de error: `224.0.0.1` (clase D), `0.1.2.3` (reservada), `240.1.1.1` (clase E), `192.168.10` (faltan octetos), `abc` y `9` en la cantidad de subredes.

### Captura 3. FLSM válido, clase C, cuatro subredes

```text
1
192.168.1.0
4
```

Resultado que debe verse: clase C, máscara nueva 255.255.255.192 (/26), 62 hosts útiles y las cuatro subredes de la tabla de la sección 2, todas en estado Asignada. Esta es la captura principal de la Parte 1.

### Captura 4. FLSM con redondeo a potencia de 2 (opcional, muy recomendable)

```text
1
192.168.10.15
5
```

Aquí se ven dos cosas a la vez: la IP 192.168.10.15 se corrige a la red 192.168.10.0/24, y 5 subredes obligan a prestar 3 bits (2^2 = 4 no alcanza). Máscara 255.255.255.224 (/27), 30 hosts útiles, 8 subredes generadas: 5 Asignada y 3 Disponible.

### Captura 5. VLSM válido

```text
2
192.168.10.0/24
2
Ventas
28
Soporte
6
```

Debe coincidir con la tabla de la sección 3: Ventas en 192.168.10.0/27 y Soporte en 192.168.10.32/29. Resumen: 256 totales, 40 asignadas, 216 libres.

### Captura 6. VLSM, error de validación y error de capacidad

Primero un error de entrada, en la misma opción 2:

```text
192.168.10.5/24
```

El programa debe responder que esa IP no es la red de /24 y que la correcta es 192.168.10.0/24.

Después, el caso en que los bloques no caben:

```text
192.168.10.0/28
2
Ventas
10
Soporte
6
n
```

Ventas necesita un bloque de 16 y Soporte uno de 8. La suma es 24 y la red /28 solo tiene 16. No debe aparecer un plan de direcciones. `n` vuelve al menú.

Si se quiere un error todavía más corto: red `192.168.10.0/27`, una subred llamada `Red` con `31` hosts. Ese pedido necesita 64 direcciones y la red solo tiene 32.

## 5. Consejos antes de entregar

- Probar el programa una vez de punta a punta con los datos de arriba y comprobar que los números de la captura coinciden con los de este texto. Si una captura no coincide, rehacer esa captura: no ajustar el informe a un resultado distinto.
- Ensanchar la consola antes de capturar. Si la tabla se parte en dos líneas, en el PDF se lee mal.
- Capturar la ventana completa, con la pregunta y la respuesta en la misma figura, para que se vea la interfaz de entrada y la de salida.
- Incluir al menos un error. El enunciado pide un caso de validación, no solo el caso feliz.
- Estar en condiciones de explicar, sin leer el código, por qué 5 subredes producen máscara de 8 y por qué VLSM ordena de mayor a menor. Son las dos preguntas más probables.
- Estar en condiciones de explicar por qué 28 hosts reservan 32 direcciones y no 30. La diferencia es el sobrante interno.
- No entregar la carpeta `__pycache__`. No hace falta para ejecutar y no es código fuente.
- Confirmar que el archivo que se entrega no importa `ipaddress`. El cálculo está en `utilidades_ipv4.py`.
- Si los acentos salen como símbolos raros, abrir el programa en Windows Terminal o, en el símbolo del sistema, ejecutar `chcp 65001` antes de `python main.py`.
- Repasar a mano el ejemplo de 192.168.1.0 con 4 subredes y el de 192.168.10.0/24 con Ventas y Soporte. Si el oral pide “haga uno en el pizarrón”, esos dos alcanzan.

## 6. Cómo armar la entrega

Se entregan dos cosas: la carpeta con el código y un PDF.

1. Borrar la carpeta `__pycache__` si existe. Comprimir `Calculadora-IPv4` en un zip. Dentro deben ir `main.py`, `flsm.py`, `vlsm.py`, `utilidades_ipv4.py`, `servidor.py`, `web` y este archivo.
2. El PDF lleva portada con los nombres y las secciones 1, 2 y 3 de este documento, copiadas como explicación del algoritmo.
3. Las capturas que pide el enunciado son las de la consola, porque el trabajo pide un menú en texto. Se obtienen con `python main.py --consola` y los datos de la sección 4. En cada figura tienen que verse la pregunta y la respuesta, con la ventana ancha.
4. La interfaz del navegador (`python main.py`) explica cada número con los datos recién escritos. Puede ir en el PDF como apoyo, además de la consola, no en lugar de ella.
5. Incluir al menos un caso que falle: `127.0.0.1` en FLSM, o `192.168.10.0/28` con Ventas 10 y Soporte 6 en VLSM.
