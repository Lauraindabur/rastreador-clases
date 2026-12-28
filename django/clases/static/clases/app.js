// Solo interacción de la pantalla. Los datos los maneja Django.
const $ = (id) => document.getElementById(id);
const overlay = $('modal-overlay');
const form = $('modal-form');

function elegirEstado(estado) {
  form.elements.status.value = estado;
  document.querySelectorAll('.option-btn').forEach(b =>
    b.classList.toggle('selected', b.dataset.estado === estado));
  $('reason-field').classList.toggle('visible', estado === 'cancelada');
  if (estado !== 'cancelada') $('reason-text').value = '';
  $('save-btn').disabled = !estado;
}

function abrirModal(clase, tab, fecha) {
  form.reset();
  form.elements.class_number.value = clase;
  form.elements.tab.value = tab;
  form.elements.session_date.value = fecha;
  $('modal-class-title').textContent = `Clase ${clase}`;
  elegirEstado('');
  overlay.classList.add('active');
}

const cerrarModal = () => overlay.classList.remove('active');

function animarNumero(el, destino) {
  const inicio = parseInt(el.textContent) || 0;
  const t0 = performance.now();
  const paso = (ahora) => {
    const avance = Math.min((ahora - t0) / 400, 1);
    el.textContent = Math.round(inicio + (destino - inicio) * avance);
    if (avance < 1) requestAnimationFrame(paso);
  };
  requestAnimationFrame(paso);
}

document.querySelectorAll('.month-tab').forEach(tab => tab.addEventListener('click', () => {
  document.querySelectorAll('.month-tab').forEach(t => {
    t.classList.toggle('active', t === tab);
    t.setAttribute('aria-selected', t === tab);
  });
  $('tabs-slider').style.transform = tab.dataset.tab === 'next' ? 'translateX(-50%)' : 'translateX(0)';
  $('stats-month-label').textContent = tab.dataset.etiqueta;
  $('current-month-label').textContent = tab.dataset.nombre;
  animarNumero($('stat-total'), +tab.dataset.total);
  animarNumero($('stat-done'), +tab.dataset.hechas);
  animarNumero($('stat-cancelled'), +tab.dataset.canceladas);
}));

document.querySelectorAll('.class-btn').forEach(b => b.addEventListener('click', () =>
  abrirModal(b.dataset.clase, b.dataset.tab, b.dataset.fecha)));
document.querySelectorAll('.option-btn').forEach(b => b.addEventListener('click', () =>
  elegirEstado(b.dataset.estado)));
$('close-btn').addEventListener('click', cerrarModal);
overlay.addEventListener('click', (e) => { if (e.target === overlay) cerrarModal(); });

document.querySelectorAll('.month-header').forEach(h => {
  const alternar = () => h.parentElement.classList.toggle('open');
  h.addEventListener('click', alternar);
  h.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); alternar(); }
  });
});

document.querySelectorAll('.todo-checkbox').forEach(c =>
  c.addEventListener('change', () => c.form.submit()));

// Confirmar borrados y evitar el doble envío.
document.querySelectorAll('form').forEach(f => f.addEventListener('submit', (e) => {
  if (f.dataset.confirmar && !confirm(f.dataset.confirmar)) return e.preventDefault();
  if (f.dataset.enviado) return e.preventDefault();
  f.dataset.enviado = '1';
  if (f === form) $('save-btn').innerHTML = '<span class="loading-spinner"></span>';
}));

const toast = $('toast');
if (toast) {
  setTimeout(() => toast.classList.add('show'), 10);
  setTimeout(() => toast.classList.remove('show'), 3500);
}

// Si no se pudo guardar, se recupera lo que se había escrito.
const reintento = JSON.parse($('reintento').textContent);
if (reintento && reintento.clase) {
  const c = reintento.clase;
  abrirModal(c.class_number, document.querySelector('.month-tab.active').dataset.tab, c.session_date);
  elegirEstado(c.status);
  $('reason-text').value = c.reason || '';
}
