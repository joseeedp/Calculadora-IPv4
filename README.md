# Calculadora-IPv4
## Redes I UAH 0801
- **Jose Palacios** _V-30.154.321_
- **Hector Vargas** _V-29.953.424_

Calculadora de subredes IPv4. Parte 1: FLSM (máscara de longitud fija). Parte 2: VLSM (máscara de longitud variable). Solo usa Python estándar: no usa `ipaddress` ni librerías externas.

## Cómo ejecutar

Desde esta carpeta:

```text
python main.py
```

Eso abre la interfaz en el navegador. Deje la ventana de Python abierta mientras la usa.

Para la consola (la que pide el enunciado en las capturas):

```text
python main.py --consola
```

## Archivos

- `main.py`: arranque (web por defecto, consola con `--consola`).
- `flsm.py`: Parte 1, FLSM.
- `vlsm.py`: Parte 2, VLSM.
- `utilidades_ipv4.py`: validación, conversión de direcciones y máscaras.
- `servidor.py`: interfaz local en el navegador.
- `web/`: HTML, CSS y JavaScript de la interfaz.
- `INFORME_PARA_PDF.md`: texto para el informe, guía de capturas y consejos de entrega.
