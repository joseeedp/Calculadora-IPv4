/* Interfaz de la calculadora.
   El navegador solo pide el plan. Los números los calcula Python. */

const COLORES = ["#1d6b45", "#1d5f78", "#8a5a28", "#3d4f73", "#6e4a62", "#3f6b45"];

const estado = {
  modo: "flsm",
  cantidad: 4,
};

const vacioTitulo = document.getElementById("vacio-titulo");
const leccionFlsm = document.getElementById("leccion-flsm");
const leccionVlsm = document.getElementById("leccion-vlsm");
const esquema = document.querySelector(".esquema");
const panelFlsm = document.getElementById("panel-flsm");
const panelVlsm = document.getElementById("panel-vlsm");
const formulario = document.getElementById("formulario");
const errorFormulario = document.getElementById("error-formulario");
const botonCalcular = document.getElementById("calcular");
const resultado = document.getElementById("resultado");
const vacio = document.getElementById("vacio");
const filas = document.getElementById("filas");

document.querySelectorAll(".modo").forEach((boton) => {
  boton.addEventListener("click", () => cambiarModo(boton.dataset.modo));
});

document.querySelectorAll("[data-cantidad]").forEach((boton) => {
  boton.addEventListener("click", () => {
    estado.cantidad = Number(boton.dataset.cantidad);
    document.querySelectorAll("[data-cantidad]").forEach((otro) => {
      otro.classList.toggle("activa", otro === boton);
    });
    actualizarAyudaCantidad();
    ocultarResultado();
  });
});

document.getElementById("agregar-fila").addEventListener("click", () => {
  const actuales = leerFilas();
  if (actuales.length >= 32) {
    mostrarError("Un plan admite como máximo 32 subredes.");
    return;
  }
  actuales.push({ nombre: "", hosts: "" });
  dibujarFilas(actuales);
  ocultarResultado();
});

filas.addEventListener("click", (evento) => {
  const boton = evento.target.closest("[data-quitar]");
  if (!boton) return;
  const actuales = leerFilas();
  if (actuales.length === 1) return;
  actuales.splice(Number(boton.dataset.quitar), 1);
  dibujarFilas(actuales);
  ocultarResultado();
});

filas.addEventListener("input", () => ocultarResultado());

document.getElementById("ejemplo").addEventListener("click", cargarEjemplo);
formulario.addEventListener("submit", (evento) => {
  evento.preventDefault();
  calcular();
});

let relojVista = 0;
document.getElementById("direccion-flsm").addEventListener("input", () => {
  ocultarResultado();
  programarVista("flsm");
});
document.getElementById("red-vlsm").addEventListener("input", () => {
  ocultarResultado();
  programarVista("vlsm");
});

dibujarFilas([
  { nombre: "Ventas", hosts: "28" },
  { nombre: "Soporte", hosts: "6" },
]);
actualizarAyudaCantidad();
programarVista("flsm");

function cambiarModo(modo) {
  estado.modo = modo;
  document.querySelectorAll(".modo").forEach((boton) => {
    boton.classList.toggle("activo", boton.dataset.modo === modo);
  });
  panelFlsm.hidden = modo !== "flsm";
  panelVlsm.hidden = modo !== "vlsm";
  errorFormulario.textContent = "";
  resultado.hidden = true;
  resultado.replaceChildren();
  vacio.hidden = false;
  leccionFlsm.hidden = modo !== "flsm";
  leccionVlsm.hidden = modo !== "vlsm";
  if (modo === "flsm") {
    vacioTitulo.textContent = "Subredes del mismo tamaño";
    esquema.classList.remove("variable");
  } else {
    vacioTitulo.textContent = "Cada grupo, del tamaño que necesita";
    esquema.classList.add("variable");
  }
  programarVista(modo);
}

function actualizarAyudaCantidad() {
  const ayuda = document.getElementById("ayuda-cantidad");
  const cantidad = estado.cantidad;
  if (cantidad === 4 || cantidad === 8) {
    const bits = cantidad === 4 ? 2 : 3;
    ayuda.textContent = `${cantidad} ya es potencia de 2, porque 2^${bits} = ${cantidad}. Van a salir exactamente ${cantidad} subredes, todas del mismo tamaño.`;
    return;
  }
  ayuda.textContent = `${cantidad} no es potencia de 2. Con 4 no alcanza, así que se crean 8 subredes iguales y ${8 - cantidad} quedan marcadas como disponibles.`;
}

function ocultarResultado() {
  if (resultado.hidden) return;
  resultado.hidden = true;
  resultado.replaceChildren();
  vacio.hidden = false;
}

function programarVista(modo) {
  window.clearTimeout(relojVista);
  relojVista = window.setTimeout(() => actualizarFicha(modo), 180);
}

async function actualizarFicha(modo) {
  const ficha = document.getElementById(modo === "flsm" ? "ficha-flsm" : "ficha-vlsm");
  const direccion = modo === "flsm"
    ? document.getElementById("direccion-flsm").value
    : document.getElementById("red-vlsm").value;

  if (direccion.trim() === "") {
    ficha.textContent = "";
    ficha.classList.remove("error");
    return;
  }

  const datos = await consultar("/api/vista", { modo, direccion });
  if (!datos) return;
  if (!datos.completo) {
    ficha.textContent = "";
    ficha.classList.remove("error");
    return;
  }
  if (!datos.ok) {
    ficha.textContent = datos.mensaje;
    ficha.classList.add("error");
    return;
  }
  ficha.classList.remove("error");
  if (modo === "flsm") {
    ficha.textContent = fraseClase(datos.clase, datos.mascara, datos.prefijo);
  } else {
    const prefijo = Number(String(datos.red).split("/")[1]);
    const capacidad = 2 ** (32 - prefijo);
    ficha.textContent = `Clase ${datos.clase}. El /${prefijo} cuenta los bits que identifican la red. En ${datos.red} hay ${miles(capacidad)} direcciones para repartir.`;
  }
}

function dibujarFilas(valores) {
  filas.replaceChildren();
  valores.forEach((fila, indice) => {
    const caja = document.createElement("div");
    caja.className = "fila";

    const nombre = document.createElement("input");
    nombre.type = "text";
    nombre.placeholder = "Nombre";
    nombre.value = fila.nombre;
    nombre.setAttribute("aria-label", `Nombre de la subred ${indice + 1}`);
    nombre.maxLength = 40;

    const hosts = document.createElement("input");
    hosts.inputMode = "numeric";
    hosts.placeholder = "Hosts";
    hosts.value = fila.hosts;
    hosts.setAttribute("aria-label", `Hosts de la subred ${indice + 1}`);

    const quitar = document.createElement("button");
    quitar.type = "button";
    quitar.className = "quitar";
    quitar.dataset.quitar = String(indice);
    quitar.textContent = "×";
    quitar.setAttribute("aria-label", `Quitar subred ${indice + 1}`);

    caja.append(nombre, hosts, quitar);
    filas.append(caja);
  });
}

function leerFilas() {
  return [...filas.querySelectorAll(".fila")].map((fila) => ({
    nombre: fila.querySelectorAll("input")[0].value,
    hosts: fila.querySelectorAll("input")[1].value,
  }));
}

function cargarEjemplo() {
  errorFormulario.textContent = "";
  if (estado.modo === "flsm") {
    document.getElementById("direccion-flsm").value = "192.168.1.0";
    document.querySelector('[data-cantidad="4"]').click();
    programarVista("flsm");
  } else {
    document.getElementById("red-vlsm").value = "192.168.10.0/24";
    dibujarFilas([
      { nombre: "Ventas", hosts: "28" },
      { nombre: "Soporte", hosts: "6" },
    ]);
    programarVista("vlsm");
  }
  calcular();
}

async function calcular() {
  errorFormulario.textContent = "";
  botonCalcular.disabled = true;
  botonCalcular.textContent = "Calculando…";

  try {
    if (estado.modo === "flsm") {
      const datos = await consultar("/api/flsm", {
        direccion: document.getElementById("direccion-flsm").value,
        subredes: estado.cantidad,
      });
      if (!datos) return;
      if (!datos.ok) {
        mostrarError(datos.mensaje);
        return;
      }
      dibujarFlsm(datos.plan);
    } else {
      const datos = await consultar("/api/vlsm", {
        red: document.getElementById("red-vlsm").value,
        subredes: leerFilas(),
      });
      if (!datos) return;
      if (!datos.ok && !datos.pasos) {
        mostrarError(datos.mensaje);
        return;
      }
      dibujarVlsm(datos);
    }
  } finally {
    botonCalcular.disabled = false;
    botonCalcular.textContent = "Calcular plan";
  }
}

async function consultar(ruta, cuerpo) {
  try {
    const respuesta = await fetch(ruta, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(cuerpo),
    });
    const tipo = respuesta.headers.get("Content-Type") || "";
    if (!tipo.includes("application/json")) {
      mostrarError("No hay conexión con el programa. Deje abierta la ventana de Python.");
      return null;
    }
    return await respuesta.json();
  } catch (error) {
    mostrarError("No hay conexión con el programa. Deje abierta la ventana de Python.");
    return null;
  }
}

function mostrarError(mensaje) {
  errorFormulario.textContent = mensaje;
}

function prepararResultado() {
  vacio.hidden = true;
  resultado.hidden = false;
  resultado.replaceChildren();
  resultado.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function dibujarFlsm(plan) {
  prepararResultado();
  resultado.append(cabeceraPlan(
    "FLSM · todas las subredes miden lo mismo",
    `Clase ${plan.clase} · /${plan.nuevo_prefijo}`,
    `${plan.red_base} queda partida en ${plan.cantidad_generada} pedazos iguales.`
  ));

  if (plan.ip_ajustada) {
    resultado.append(aviso(
      `Escribió ${plan.direccion_ingresada}. Esa dirección pertenece a un equipo, no es el nombre de la red. El nombre de esta red es ${plan.red_base}. Las subredes se cuentan desde el nombre, así que el plan usa esa.`
    ));
  }

  resultado.append(metricas([
    ["Clase", plan.clase],
    ["Máscara nueva", plan.mascara_nueva],
    ["Prefijo", `/${plan.nuevo_prefijo}`],
    ["Equipos por subred", miles(plan.hosts_utiles)],
  ]));

  const primera = plan.subredes[0];
  const segunda = plan.subredes[1];
  const sobran = plan.cantidad_generada - plan.subredes_solicitadas;
  const frasePotencia = sobran === 0
    ? `Pidió ${plan.subredes_solicitadas} subredes. Ese número ya es una potencia de 2, porque 2^${plan.bits_prestados} = ${plan.potencia}. Se crean exactamente ${plan.cantidad_generada} y todas quedan asignadas.`
    : `Pidió ${plan.subredes_solicitadas} subredes. Una máscara solo puede crear 2, 4, 8 o 16 subredes iguales: nunca 5, 6 ni 7. 2^${plan.bits_prestados - 1} = ${plan.potencia_anterior} no alcanza. 2^${plan.bits_prestados} = ${plan.potencia} sí alcanza. Se crean ${plan.cantidad_generada}. Las primeras ${plan.subredes_solicitadas} son las que pidió. Las otras ${sobran} dicen Disponible: la máscara las creó, pero este pedido no las usa.`;

  resultado.append(leccion("Qué acaba de pasar", [
    fraseClase(plan.clase, plan.mascara_original, plan.prefijo_original),
    frasePotencia,
    `Esos ${plan.bits_prestados} bits se llaman bits prestados. Antes servían para distinguir un equipo de otro. Ahora sirven para distinguir una subred de otra. Por eso el prefijo pasa de /${plan.prefijo_original} a /${plan.nuevo_prefijo} y la máscara nueva es ${plan.mascara_nueva}.`,
    `En la máscara, 255 quiere decir que ese número completo identifica la red. 0 quiere decir que ese número completo identifica al equipo. En el dibujo de abajo, los bits dorados son los ${plan.bits_prestados} que cambiaron de equipo a red.`,
    `Quedan ${plan.bits_host} bits para los equipos. 2^${plan.bits_host} = ${miles(plan.direcciones_por_subred)} direcciones en cada subred. De esas, la primera es el nombre de la subred y la última es el aviso general (broadcast). Los equipos que sí se pueden conectar son ${miles(plan.direcciones_por_subred)} − 2 = ${miles(plan.hosts_utiles)}.`,
  ]));

  resultado.append(tituloSeccion("La máscara, bit por bit"));
  resultado.append(mascarasBinarias(plan));

  resultado.append(tituloSeccion("La misma cuenta, escrita en fórmula"));
  resultado.append(listaProcedimiento([
    `Bits prestados: el menor n con 2^n ≥ ${plan.subredes_solicitadas}. 2^${plan.bits_prestados - 1} = ${plan.potencia_anterior} no alcanza; 2^${plan.bits_prestados} = ${plan.potencia} sí. Se prestan ${plan.bits_prestados} bits.`,
    `Nuevo prefijo: /${plan.prefijo_original} + ${plan.bits_prestados} = /${plan.nuevo_prefijo}.`,
    `Bits de equipo: h = 32 − ${plan.nuevo_prefijo} = ${plan.bits_host}. Equipos útiles: 2^${plan.bits_host} − 2 = ${miles(plan.hosts_utiles)}.`,
    `Salto hasta la subred siguiente: ${miles(plan.direcciones_por_subred)} direcciones.`,
    sobran === 0
      ? `Se pidieron ${plan.subredes_solicitadas} y 2^n coincide, así que todas quedan asignadas.`
      : `Se pidieron ${plan.subredes_solicitadas}, pero FLSM crea ${plan.cantidad_generada}. Las últimas ${sobran} quedan disponibles.`,
  ]));

  const lectura = [
    `${primera.red} es la dirección de red. Es el nombre de la subred. No se configura en ningún computador.`,
    `${primera.primera} es la primera dirección que sí se le puede dar a un equipo.`,
    `${primera.ultima} es la última dirección que sí se le puede dar a un equipo. Entre esas dos, contando las dos, hay ${miles(plan.hosts_utiles)} equipos posibles.`,
    `${primera.broadcast} es el broadcast. Un mensaje enviado a esa dirección lo reciben todos los equipos de esta subred, y ninguno de las demás.`,
  ];
  if (segunda) {
    lectura.push(`La subred 2 no empieza en ${segunda.red} por casualidad. A ${primera.red} se le suman las ${miles(plan.direcciones_por_subred)} direcciones del bloque y ahí empieza la siguiente. Todas las filas se leen igual.`);
  }
  resultado.append(leccion("Cómo leer la primera fila", lectura));

  resultado.append(tituloSeccion("Tabla completa"));
  resultado.append(tabla(
    ["Número", "Dirección de red", "Primera IP utilizable", "Última IP utilizable", "Broadcast", "Estado"],
    plan.subredes.map((subred) => ({
      clase: subred.estado === "Disponible" ? "disponible" : "",
      celdas: [
        subred.numero,
        subred.red,
        subred.primera,
        subred.ultima,
        subred.broadcast,
        estadoCelda(subred.estado),
      ],
    }))
  ));
}

function dibujarVlsm(datos) {
  prepararResultado();
  resultado.append(cabeceraPlan(
    "VLSM · cada grupo recibe el tamaño que necesita",
    datos.red_base,
    `Clase ${datos.clase}. Primero el grupo más grande, después los demás.`
  ));

  const capacidad = datos.capacidad;
  const cabe = capacidad.necesarias <= capacidad.total;
  if (!datos.ok) {
    const grandes = capacidad.demasiado_grandes || [];
    const detalle = grandes.map((item) =>
      `${item.nombre} sola necesita un bloque de ${miles(item.direcciones)} direcciones, y la red entera tiene ${miles(capacidad.total)}.`
    ).join(" ");
    resultado.append(fallo(
      `No se reparte ninguna dirección. ${datos.mensaje} ${detalle} Publicar direcciones que se salen de la red sería un plan falso. Pida menos equipos, quite un grupo, o use una red más grande (un número después de la barra más chico, como /24).`.replace(/\s+/g, " ").trim()
    ));
  }

  const nombres = datos.pasos.map((paso) => paso.nombre);
  const parrafosGrupos = datos.pasos.map((paso) => {
    const deMas = paso.hosts_disponibles - paso.hosts;
    const sobrante = deMas > 0
      ? ` Pidió ${miles(paso.hosts)} y el bloque deja sitio para ${miles(paso.hosts_disponibles)}. Esos ${miles(deMas)} de más se quedan dentro de ${paso.nombre}: no se le pueden pasar a otro grupo, porque este bloque ya tiene su máscara.`
      : ` El bloque calza justo con lo pedido.`;
    return `${paso.nombre} necesita lugar para ${miles(paso.hosts)} equipos. Además hay que guardar 2 direcciones que no son de nadie: el nombre de la red y el broadcast. Un bloque que solo deja ${miles(paso.hosts_anterior)} equipos no alcanza. El siguiente deja ${miles(paso.hosts_disponibles)}, así que ${paso.nombre} recibe ${miles(paso.direcciones)} direcciones, con máscara ${paso.mascara} (/${paso.prefijo}).${sobrante}`;
  });
  if (nombres.length > 1) {
    parrafosGrupos.unshift(
      `El orden quedó ${nombres.join(", ")}. Va de quien más equipos pide a quien menos. Un bloque grande solo puede empezar en ciertas direcciones. Si el grupo chico fuera primero, el grande podría caer en un número que no sirve para su tamaño.`
    );
  }

  resultado.append(leccion("Por qué cada grupo recibe ese tamaño", parrafosGrupos));
  resultado.append(leccion("Si todo eso cabe en la red", [
    cabe
      ? `La red tiene ${miles(capacidad.total)} direcciones, porque 2^${capacidad.exponente} = ${miles(capacidad.total)}. Los bloques, ya redondeados, suman ${miles(capacidad.necesarias)}. ${miles(capacidad.necesarias)} no pasa de ${miles(capacidad.total)}, así que el pedido cabe y se puede asignar.`
      : `La red tiene ${miles(capacidad.total)} direcciones (2^${capacidad.exponente}) y los bloques suman ${miles(capacidad.necesarias)}. ${miles(capacidad.necesarias)} es más que ${miles(capacidad.total)}. No cabe, y por eso no hay tabla de direcciones.`,
  ]));

  if (!datos.ok || !datos.subredes) return;

  resultado.append(tituloSeccion("La red, de izquierda a derecha"));
  resultado.append(barraDeUso(datos));
  resultado.append(parrafoNota("Cada color es un grupo, del tamaño que le tocó. Lo rayado es lo que todavía no se ha repartido. El dibujo respeta el tamaño real: un grupo de 32 direcciones se ve cuatro veces más ancho que uno de 8."));

  const primera = datos.subredes[0];
  const segunda = datos.subredes[1];
  const lectura = [
    `Mire a ${primera.nombre}, que es la primera fila.`,
    `${primera.red} es su dirección de red: el nombre del grupo. No se le pone a un computador.`,
    `${primera.primera} es el primer equipo. ${primera.ultima} es el último equipo.`,
    `${primera.broadcast} es el broadcast de ${primera.nombre}. Lo oyen solo los equipos de ese grupo.`,
  ];
  if (segunda) {
    lectura.push(`${segunda.nombre} empieza justo después, en ${segunda.red}. Entre un grupo y el siguiente no se deja un hueco.`);
  }
  resultado.append(leccion("Cómo leer la tabla", lectura));

  resultado.append(tabla(
    ["Subred", "Pedidos", "Disponibles", "Red", "Máscara", "Primera útil", "Última útil", "Broadcast"],
    datos.subredes.map((subred) => ({
      clase: "",
      celdas: [
        celdaNombre(subred.nombre),
        miles(subred.hosts_solicitados),
        miles(subred.hosts_disponibles),
        subred.red,
        subred.mascara,
        subred.primera,
        subred.ultima,
        subred.broadcast,
      ],
    }))
  ));

  const resumen = datos.resumen;
  resultado.append(metricas([
    ["Direcciones del bloque", miles(resumen.total)],
    ["Ya repartidas", miles(resumen.asignadas)],
    ["Todavía libres", miles(resumen.libres)],
  ]));

  const cierre = [
    `De las ${miles(resumen.asignadas)} direcciones repartidas, ${miles(resumen.reservadas)} no son equipos: son el nombre de red y el broadcast de cada grupo, dos por grupo.`,
    `Dentro de los bloques hay sitio para ${miles(resumen.hosts_disponibles)} equipos y se pidieron ${miles(resumen.hosts_solicitados)}.`,
  ];
  if (resumen.sobrantes > 0) {
    cierre.push(`Sobran ${miles(resumen.sobrantes)} dentro de los bloques. Ese sobrante no se puede recortar y dárselo a otro grupo.`);
  }
  if (resumen.libres > 0) {
    cierre.push(`Lo que sí queda para un grupo futuro va de ${resumen.primera_libre} a ${resumen.ultima_libre}. Son ${miles(resumen.libres)} direcciones, al final de la red.`);
  } else {
    cierre.push("La red quedó llena. No hay un tramo libre al final.");
  }
  resultado.append(leccion("El cierre, en una frase", cierre));
}

function fraseClase(clase, mascara, prefijo) {
  if (clase === "A") {
    return `El primer número está entre 1 y 126. Eso es clase A. De fábrica, solo ese primer número identifica la red y los otros tres identifican equipos. La máscara de fábrica es ${mascara}, que también se escribe /${prefijo}.`;
  }
  if (clase === "B") {
    return `El primer número está entre 128 y 191. Eso es clase B. De fábrica, los dos primeros números identifican la red y los dos últimos identifican equipos. La máscara de fábrica es ${mascara} (/${prefijo}).`;
  }
  return `El primer número está entre 192 y 223. Eso es clase C. De fábrica, los tres primeros números identifican la red y solo el último identifica equipos. La máscara de fábrica es ${mascara} (/${prefijo}).`;
}

function cabeceraPlan(materia, titulo, detalle) {
  const cabecera = document.createElement("div");
  cabecera.className = "cabecera-plan";
  const bloque = document.createElement("div");
  const etiqueta = document.createElement("p");
  etiqueta.className = "materia";
  etiqueta.textContent = materia;
  const encabezado = document.createElement("h2");
  encabezado.textContent = titulo;
  const texto = document.createElement("p");
  texto.textContent = detalle;
  bloque.append(etiqueta, encabezado, texto);
  cabecera.append(bloque);
  return cabecera;
}

function aviso(texto) {
  return cajaMensaje("aviso", texto);
}

function fallo(texto) {
  return cajaMensaje("fallo", texto);
}

function cajaMensaje(clase, texto) {
  const caja = document.createElement("div");
  caja.className = clase;
  caja.textContent = texto;
  return caja;
}

function tituloSeccion(texto) {
  const titulo = document.createElement("h3");
  titulo.className = "seccion";
  titulo.textContent = texto;
  return titulo;
}

function leccion(titulo, parrafos) {
  const seccion = document.createElement("section");
  seccion.className = "leccion";
  const encabezado = document.createElement("h3");
  encabezado.textContent = titulo;
  seccion.append(encabezado);
  parrafos.forEach((texto) => {
    const parrafo = document.createElement("p");
    parrafo.textContent = texto;
    seccion.append(parrafo);
  });
  return seccion;
}

function parrafoNota(texto) {
  const nota = document.createElement("p");
  nota.className = "nota";
  nota.textContent = texto;
  return nota;
}

function metricas(pares) {
  const caja = document.createElement("div");
  caja.className = pares.length === 3 ? "resumen-numeros" : "metricas";
  pares.forEach(([etiqueta, valor]) => {
    const tarjeta = document.createElement("div");
    tarjeta.className = "metrica";
    const titulo = document.createElement("span");
    titulo.textContent = etiqueta;
    const fuerte = document.createElement("strong");
    fuerte.textContent = valor;
    tarjeta.append(titulo, fuerte);
    caja.append(tarjeta);
  });
  return caja;
}

function mascarasBinarias(plan) {
  const caja = document.createElement("div");
  caja.className = "mascaras";
  caja.append(lineaBits(
    `Clase /${plan.prefijo_original}`,
    plan.binario_original,
    plan.prefijo_original,
    plan.prefijo_original
  ));
  caja.append(lineaBits(
    `Nueva /${plan.nuevo_prefijo}`,
    plan.binario_nuevo,
    plan.prefijo_original,
    plan.nuevo_prefijo
  ));
  const nota = document.createElement("p");
  nota.className = "nota";
  nota.textContent = "En dorado, los bits que pasaron de host a red.";
  caja.append(nota);
  return caja;
}

function lineaBits(etiqueta, binario, desde, hasta) {
  const linea = document.createElement("div");
  linea.className = "mascara-linea";
  const nombre = document.createElement("em");
  nombre.textContent = etiqueta;
  const bits = document.createElement("div");
  bits.className = "bits";
  let posicion = 0;
  for (const caracter of binario) {
    const celda = document.createElement("i");
    if (caracter === ".") {
      celda.className = "punto";
      celda.textContent = ".";
    } else {
      const prestado = posicion >= desde && posicion < hasta;
      celda.className = prestado ? "prestado" : (caracter === "1" ? "uno" : "");
      celda.textContent = caracter;
      posicion += 1;
    }
    bits.append(celda);
  }
  linea.append(nombre, bits);
  return linea;
}

function listaProcedimiento(textos) {
  const lista = document.createElement("ol");
  lista.className = "procedimiento";
  textos.forEach((texto, indice) => {
    const item = document.createElement("li");
    const numero = document.createElement("b");
    numero.textContent = String(indice + 1);
    const frase = document.createElement("span");
    frase.textContent = texto;
    item.append(numero, frase);
    lista.append(item);
  });
  return lista;
}

function tabla(encabezados, filasTabla) {
  const contenedor = document.createElement("div");
  contenedor.className = "tabla-contenedor";
  const tablaNodo = document.createElement("table");
  const cabecera = document.createElement("thead");
  const filaCabecera = document.createElement("tr");
  encabezados.forEach((titulo) => {
    const celda = document.createElement("th");
    celda.textContent = titulo;
    filaCabecera.append(celda);
  });
  cabecera.append(filaCabecera);

  const cuerpo = document.createElement("tbody");
  filasTabla.forEach((fila) => {
    const tr = document.createElement("tr");
    if (fila.clase) tr.className = fila.clase;
    fila.celdas.forEach((valor) => {
      const td = document.createElement("td");
      if (valor instanceof Node) {
        td.append(valor);
        if (valor.classList && valor.classList.contains("nombre")) td.classList.add("nombre");
      } else {
        td.textContent = String(valor);
      }
      tr.append(td);
    });
    cuerpo.append(tr);
  });

  tablaNodo.append(cabecera, cuerpo);
  contenedor.append(tablaNodo);
  return contenedor;
}

function estadoCelda(texto) {
  const span = document.createElement("span");
  span.className = "estado " + (texto === "Disponible" ? "disponible" : "asignada");
  span.textContent = texto;
  return span;
}

function celdaNombre(nombre) {
  const span = document.createElement("span");
  span.className = "nombre";
  span.textContent = nombre;
  return span;
}

function barraDeUso(datos) {
  const envoltura = document.createElement("div");
  const barra = document.createElement("div");
  barra.className = "barra";
  const leyenda = document.createElement("div");
  leyenda.className = "leyenda";
  const total = datos.resumen.total;

  datos.subredes.forEach((subred, indice) => {
    const color = COLORES[indice % COLORES.length];
    const tramo = document.createElement("span");
    tramo.style.width = (subred.direcciones / total * 100) + "%";
    tramo.style.background = color;
    if (subred.direcciones / total > 0.08) tramo.textContent = subred.nombre;
    barra.append(tramo);

    const item = document.createElement("span");
    const marca = document.createElement("i");
    marca.style.background = color;
    item.append(marca, document.createTextNode(`${subred.nombre} · ${miles(subred.direcciones)}`));
    leyenda.append(item);
  });

  if (datos.resumen.libres > 0) {
    const libre = document.createElement("span");
    libre.className = "libre";
    libre.style.width = (datos.resumen.libres / total * 100) + "%";
    barra.append(libre);
    const item = document.createElement("span");
    const marca = document.createElement("i");
    marca.style.background = "#e4d9c8";
    item.append(marca, document.createTextNode(`Libre · ${miles(datos.resumen.libres)}`));
    leyenda.append(item);
  }

  envoltura.append(barra, leyenda);
  return envoltura;
}

function miles(numero) {
  return Number(numero).toLocaleString("es-ES");
}
