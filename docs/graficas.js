// Totales de Bogotá, calculados desde datos/DataLimpia
const series = {
  casos: { max: 400, unidad: '', marcar: [2021, 2023, 2025], datos: [[2021, 135], [2022, 218], [2023, 388], [2024, 342], [2025, 257]] },
  cumplimiento: { max: 100, unidad: '\u00a0%', marcar: [2019, 2025], datos: [[2019, 36.0], [2020, 56.7], [2021, 51.7], [2022, 69.2], [2023, 67.7], [2024, 82.5], [2025, 94.1]] },
  cobertura: { max: 100, unidad: '\u00a0%', marcar: [2013, 2024, 2025], datos: [[2013, 61.47], [2014, 57.3], [2015, 65.5], [2016, 63.2], [2017, 62.6], [2018, 69.8], [2019, 65.3], [2020, 54.8], [2021, 81.0], [2022, 65.8], [2023, 66.3], [2024, 62.4], [2025, 26.0]] },
};

const nodo = (tipo, atributos, texto) => {
  const n = document.createElementNS('http://www.w3.org/2000/svg', tipo);
  for (const k in atributos) n.setAttribute(k, atributos[k]);
  if (texto !== undefined) n.textContent = texto;
  return n;
};
const numero = (v, d) => v.toLocaleString('es-CO', { maximumFractionDigits: d });

function dibujar(svg, activo) {
  const s = series[svg.dataset.serie];
  const ancho = svg.clientWidth, base = svg.clientHeight - 28, alto = base - 34, borde = 7;
  const n = s.datos.length - 1;
  const x = i => borde + (ancho - 2 * borde) * i / n;
  const y = v => base - alto * v / s.max;
  // Mantiene cada etiqueta dentro de la gráfica
  const ancla = i => i === 0 ? { x: 0, 'text-anchor': 'start' }
    : i === n ? { x: ancho, 'text-anchor': 'end' }
    : { x: Math.min(Math.max(x(i), 24), ancho - 24), 'text-anchor': 'middle' };

  // La lectura grande muestra el último año o el que se esté señalando
  const elegido = activo ?? n;
  const [anio, valor] = s.datos[elegido];
  const detalle = document.createElement('span');
  detalle.textContent = anio;
  svg.previousElementSibling.replaceChildren(numero(valor, activo === undefined ? 0 : 1) + s.unidad, detalle);

  const linea = s.datos.map((d, i) => (i ? 'L' : 'M') + x(i) + ' ' + y(d[1])).join('');
  svg.replaceChildren(
    nodo('path', { class: 'area', d: `${linea}L${x(n)} ${base}L${x(0)} ${base}Z` }),
    nodo('line', { class: 'base', x1: 0, x2: ancho, y1: base, y2: base }),
  );
  if (activo !== undefined) svg.append(nodo('line', { class: 'guia', x1: x(activo), x2: x(activo), y1: 0, y2: base }));
  svg.append(nodo('path', { class: 'linea', pathLength: 1, d: linea }));

  if (activo === undefined) {
    for (const i of s.datos.keys()) {
      const [a, v] = s.datos[i];
      if (i === n || !s.marcar.includes(a)) continue;
      svg.append(nodo('circle', { class: 'hueco', cx: x(i), cy: y(v), r: 4 }));
      // Si la línea sube desde el primer punto, el valor va debajo para no pisarla
      const alturaTexto = i === 0 && s.datos[1][1] > v ? y(v) + 23 : y(v) - 13;
      svg.append(nodo('text', { class: 'valor', ...ancla(i), y: alturaTexto }, numero(v, 0) + s.unidad));
      // El penúltimo año chocaría con el último en pantallas angostas
      if (i !== n - 1 || ancho > 700) svg.append(nodo('text', { ...ancla(i), y: base + 22 }, a));
    }
    svg.append(nodo('text', { ...ancla(n), y: base + 22 }, anio));
  } else {
    svg.append(nodo('text', { ...ancla(activo), y: base + 22 }, anio));
  }
  svg.append(nodo('circle', { cx: x(elegido), cy: y(valor), r: 5.5 }));
}

const redibujar = new ResizeObserver(e => e.forEach(({ target }) => dibujar(target)));
// La línea se traza una sola vez, cuando la gráfica entra en pantalla
const alEntrar = new IntersectionObserver(e => e.forEach(({ target, isIntersecting }) => {
  if (!isIntersecting) return;
  alEntrar.unobserve(target);
  target.classList.add('trazar');
  setTimeout(() => target.classList.remove('trazar'), 1400);
}), { threshold: .4 });

for (const svg of document.querySelectorAll('svg[data-serie]')) {
  redibujar.observe(svg);
  alEntrar.observe(svg);
  const senalar = e => {
    svg.classList.remove('trazar');
    const caja = svg.getBoundingClientRect(), n = series[svg.dataset.serie].datos.length - 1;
    const i = Math.round((e.clientX - caja.left - 7) / (caja.width - 14) * n);
    dibujar(svg, Math.min(Math.max(i, 0), n));
  };
  svg.addEventListener('pointerdown', senalar);
  svg.addEventListener('pointermove', senalar);
  svg.addEventListener('pointerleave', () => dibujar(svg));
}

const cuerpo = document.getElementById('cifras');
for (const [anio] of series.cobertura.datos) {
  const fila = cuerpo.insertRow();
  fila.insertCell().textContent = anio;
  for (const k of ['casos', 'cumplimiento', 'cobertura']) {
    const d = series[k].datos.find(p => p[0] === anio);
    fila.insertCell().textContent = d ? numero(d[1], 1) + series[k].unidad : 'Sin dato';
  }
}
