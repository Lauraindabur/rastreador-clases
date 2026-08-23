// =====================================================
// RASTREADOR DE CLASES — app.js
// Configura tus credenciales de Supabase abajo ⬇️
// =====================================================

const SUPABASE_URL = 'https://pvphoznljubmkgcnghhn.supabase.co';
const SUPABASE_ANON_KEY = 'sb_publishable_rk1HIgUBoWkpTkn202lfeA_Yb7HOqGz';

// =====================================================

const { createClient } = supabase;
let db = null;
let selectedClass = null;
let selectedStatus = null;

// ------- Init -------
document.addEventListener('DOMContentLoaded', async () => {
  checkConfig();
  initSupabase();
  renderClassButtons();
  setupModal();
  setupTodo();
  await loadCurrentMonth();
  await loadHistory();
  await loadTodos();
});

function checkConfig() {
  if (SUPABASE_URL === 'TU_URL_AQUI' || SUPABASE_ANON_KEY === 'TU_ANON_KEY_AQUI') {
    document.getElementById('setup-notice').style.display = 'block';
  }
}

function initSupabase() {
  try {
    db = createClient(SUPABASE_URL, SUPABASE_ANON_KEY);
  } catch (e) {
    console.warn('Supabase no configurado aún.');
  }
}

// ------- Helpers de fecha -------
function getTodayISO() {
  const now = new Date();
  return now.toISOString().split('T')[0];
}

function getMonthYear(dateStr) {
  const d = dateStr ? new Date(dateStr + 'T12:00:00') : new Date();
  const y = d.getFullYear();
  const m = String(d.getMonth() + 1).padStart(2, '0');
  return `${y}-${m}`;
}

function formatMonthLabel(monthYear) {
  const [year, month] = monthYear.split('-');
  const months = [
    'Enero','Febrero','Marzo','Abril','Mayo','Junio',
    'Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'
  ];
  return `${months[parseInt(month) - 1]} ${year}`;
}

function formatDateLabel(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr + 'T12:00:00');
  return d.toLocaleDateString('es-ES', { weekday: 'long', day: 'numeric', month: 'long' });
}

function getCurrentMonthYear() {
  return getMonthYear(null);
}

// ------- Helpers de fecha (mes siguiente) -------
function getNextMonthYear() {
  const now = new Date();
  const nextMonth = new Date(now.getFullYear(), now.getMonth() + 1, 1);
  const y = nextMonth.getFullYear();
  const m = String(nextMonth.getMonth() + 1).padStart(2, '0');
  return `${y}-${m}`;
}

// Pestaña activa: 'current' o 'next'
let activeTab = 'current';

// ------- Renderizar botones en un grid específico -------
function renderClassButtonsForGrid(gridId, monthTag) {
  const grid = document.getElementById(gridId);
  grid.innerHTML = '';
  for (let i = 1; i <= 12; i++) {
    const btn = document.createElement('button');
    btn.className = 'class-btn';
    btn.id = `class-btn-${monthTag}-${i}`;
    btn.innerHTML = `
      <span class="class-num">${i}</span>
      <span class="class-label">Clase ${i}</span>
    `;
    btn.addEventListener('click', () => openModal(i, monthTag));
    grid.appendChild(btn);
  }
}

function renderClassButtons() {
  renderClassButtonsForGrid('classes-grid-current', 'current');
  renderClassButtonsForGrid('classes-grid-next', 'next');

  // Actualizar labels de tabs con nombres de mes
  document.getElementById('tab-label-current').textContent = formatMonthLabel(getCurrentMonthYear());
  document.getElementById('tab-label-next').textContent = formatMonthLabel(getNextMonthYear());
}

// ------- Cambiar pestaña -------
function switchTab(tab) {
  activeTab = tab;
  const slider = document.getElementById('tabs-slider');

  document.getElementById('tab-current').classList.toggle('active', tab === 'current');
  document.getElementById('tab-next').classList.toggle('active', tab === 'next');
  document.getElementById('tab-current').setAttribute('aria-selected', tab === 'current');
  document.getElementById('tab-next').setAttribute('aria-selected', tab === 'next');

  slider.style.transform = tab === 'next' ? 'translateX(-50%)' : 'translateX(0)';

  // Actualizar stats y cabecera para el mes de la pestaña activa
  const monthYear = tab === 'current' ? getCurrentMonthYear() : getNextMonthYear();
  updateStatsForMonth(monthYear);
}

// ------- Modal -------
function setupModal() {
  const overlay = document.getElementById('modal-overlay');
  const doneBtn = document.getElementById('done-btn');
  const cancelledBtn = document.getElementById('cancelled-btn');
  const saveBtn = document.getElementById('save-btn');
  const closeBtn = document.getElementById('close-btn');
  const reasonField = document.getElementById('reason-field');

  // Fecha por defecto = hoy
  document.getElementById('session-date').value = getTodayISO();

  doneBtn.addEventListener('click', () => {
    selectedStatus = 'hecha';
    doneBtn.classList.add('selected');
    cancelledBtn.classList.remove('selected');
    reasonField.classList.remove('visible');
    document.getElementById('reason-text').value = '';
    saveBtn.disabled = false;
  });

  cancelledBtn.addEventListener('click', () => {
    selectedStatus = 'cancelada';
    cancelledBtn.classList.add('selected');
    doneBtn.classList.remove('selected');
    reasonField.classList.add('visible');
    saveBtn.disabled = false;
  });

  saveBtn.addEventListener('click', saveSession);

  closeBtn.addEventListener('click', closeModal);

  overlay.addEventListener('click', (e) => {
    if (e.target === overlay) closeModal();
  });
}

function openModal(classNum, monthTag = 'current') {
  selectedClass = classNum;
  selectedStatus = null;

  // Fecha por defecto: hoy si es mes actual, primer día del mes siguiente si es "next"
  let defaultDate = getTodayISO();
  if (monthTag === 'next') {
    const now = new Date();
    const nextFirst = new Date(now.getFullYear(), now.getMonth() + 1, 1);
    defaultDate = nextFirst.toISOString().split('T')[0];
  }

  document.getElementById('modal-class-title').textContent = `Clase ${classNum}`;
  document.getElementById('done-btn').classList.remove('selected');
  document.getElementById('cancelled-btn').classList.remove('selected');
  document.getElementById('reason-field').classList.remove('visible');
  document.getElementById('reason-text').value = '';
  document.getElementById('session-date').value = defaultDate;
  document.getElementById('save-btn').disabled = true;

  document.getElementById('modal-overlay').classList.add('active');
}

function closeModal() {
  document.getElementById('modal-overlay').classList.remove('active');
  selectedClass = null;
  selectedStatus = null;
}

async function saveSession() {
  if (!selectedClass || !selectedStatus) return;

  if (!db) {
    showToast('⚠️ Configura Supabase primero. Ver SETUP.md', true);
    return;
  }

  const saveBtn = document.getElementById('save-btn');
  const reason = document.getElementById('reason-text').value.trim();
  const dateVal = document.getElementById('session-date').value || getTodayISO();
  const monthYear = getMonthYear(dateVal);

  saveBtn.disabled = true;
  saveBtn.innerHTML = '<span class="loading-spinner"></span>';

  try {
    const { error } = await db.from('class_sessions').insert([{
      class_number: selectedClass,
      status: selectedStatus,
      reason: reason || null,
      session_date: dateVal,
      month_year: monthYear,
    }]);

    if (error) throw error;

    showToast(selectedStatus === 'hecha'
      ? `✅ Clase ${selectedClass} registrada como hecha`
      : `❌ Clase ${selectedClass} registrada como cancelada`
    );

    closeModal();
    await loadCurrentMonth();
    await loadHistory();

  } catch (err) {
    console.error(err);
    showToast('Error al guardar. Verifica tu conexión.', true);
  } finally {
    saveBtn.disabled = false;
    saveBtn.innerHTML = 'Guardar';
  }
}

// ------- Carga de mes (ambas pestañas) -------
async function loadCurrentMonth() {
  const currentMY = getCurrentMonthYear();
  const nextMY = getNextMonthYear();

  // Mostrar nombre del mes activo en el encabezado de stats
  const activeMY = activeTab === 'current' ? currentMY : nextMY;
  document.getElementById('current-month-label').textContent = formatMonthLabel(activeMY);
  document.getElementById('stats-month-label').textContent =
    activeTab === 'current' ? 'Mes actual' : 'Mes siguiente';

  // Limpiar colores de ambas grillas
  ['current', 'next'].forEach(tag => {
    for (let i = 1; i <= 12; i++) {
      const btn = document.getElementById(`class-btn-${tag}-${i}`);
      if (btn) btn.classList.remove('status-done', 'status-cancelled');
    }
  });

  if (!db) {
    updateMonthStats(0, 0, 0);
    return;
  }

  try {
    // Traer TODAS las sesiones ordenadas por fecha (para colorear botones por cada mes)
    const { data: allData, error: allError } = await db
      .from('class_sessions')
      .select('class_number, status, session_date, month_year')
      .order('session_date', { ascending: true });

    if (allError) throw allError;

    // Colorear botones: cada pestaña solo recibe sesiones de su propio mes
    allData.forEach(session => {
      let tag = null;
      if (session.month_year === currentMY) tag = 'current';
      else if (session.month_year === nextMY) tag = 'next';

      if (tag) {
        const btn = document.getElementById(`class-btn-${tag}-${session.class_number}`);
        if (btn) {
          btn.classList.remove('status-done', 'status-cancelled');
          btn.classList.add(session.status === 'hecha' ? 'status-done' : 'status-cancelled');
        }
      }
    });

    // Calcular stats SOLO del mes de la pestaña activa
    const activeData = allData.filter(s => s.month_year === activeMY);
    const total = activeData.length;
    const done = activeData.filter(s => s.status === 'hecha').length;
    const cancelled = activeData.filter(s => s.status === 'cancelada').length;
    updateMonthStats(total, done, cancelled);

  } catch (err) {
    console.error(err);
  }
}

// Función auxiliar para refrescar stats desde switchTab (sin recargar botones)
async function updateStatsForMonth(monthYear) {
  document.getElementById('current-month-label').textContent = formatMonthLabel(monthYear);
  document.getElementById('stats-month-label').textContent =
    monthYear === getCurrentMonthYear() ? 'Mes actual' : 'Mes siguiente';

  if (!db) { updateMonthStats(0, 0, 0); return; }

  try {
    const { data, error } = await db
      .from('class_sessions')
      .select('status')
      .eq('month_year', monthYear);

    if (error) throw error;

    const total = data.length;
    const done = data.filter(s => s.status === 'hecha').length;
    const cancelled = data.filter(s => s.status === 'cancelada').length;
    updateMonthStats(total, done, cancelled);
  } catch (err) {
    console.error(err);
  }
}

function updateMonthStats(total, done, cancelled) {
  animateNumber('stat-total', total);
  animateNumber('stat-done', done);
  animateNumber('stat-cancelled', cancelled);
}


function animateNumber(id, target) {
  const el = document.getElementById(id);
  if (!el) return;
  const start = parseInt(el.textContent) || 0;
  const duration = 400;
  const startTime = performance.now();
  function update(now) {
    const elapsed = now - startTime;
    const progress = Math.min(elapsed / duration, 1);
    el.textContent = Math.round(start + (target - start) * progress);
    if (progress < 1) requestAnimationFrame(update);
  }
  requestAnimationFrame(update);
}

// ------- Historial -------
async function loadHistory() {
  const container = document.getElementById('history-container');

  if (!db) {
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">🔧</div>
        <p>Configura Supabase para ver el historial.<br>Sigue las instrucciones en <strong>SETUP.md</strong></p>
      </div>`;
    return;
  }

  try {
    const { data, error } = await db
      .from('class_sessions')
      .select('*')
      .order('session_date', { ascending: false });

    if (error) throw error;

    if (!data || data.length === 0) {
      container.innerHTML = `
        <div class="empty-state">
          <div class="empty-icon">📅</div>
          <p>Aún no hay clases registradas.<br>¡Empieza seleccionando tu primera clase!</p>
        </div>`;
      return;
    }

    // Agrupar por month_year
    const grouped = {};
    data.forEach(session => {
      const key = session.month_year;
      if (!grouped[key]) grouped[key] = [];
      grouped[key].push(session);
    });

    // Ordenar meses de más reciente a más antiguo
    const sortedMonths = Object.keys(grouped).sort((a, b) => b.localeCompare(a));

    container.innerHTML = sortedMonths.map((monthYear, idx) => {
      const sessions = grouped[monthYear];
      const done = sessions.filter(s => s.status === 'hecha').length;
      const cancelled = sessions.filter(s => s.status === 'cancelada').length;
      const isCurrentMonth = monthYear === getCurrentMonthYear();

      const sessionItems = sessions
        .sort((a, b) => new Date(b.session_date) - new Date(a.session_date))
        .map(s => `
          <div class="session-item">
            <div class="session-status-dot ${s.status === 'hecha' ? 'dot-done' : 'dot-cancelled'}"></div>
            <div class="session-info">
              <div class="session-title">Clase ${s.class_number}</div>
              <div class="session-date">${formatDateLabel(s.session_date)}</div>
              ${s.reason ? `<div class="session-reason">💬 ${s.reason}</div>` : ''}
            </div>
            <span class="session-status-label ${s.status === 'hecha' ? 'label-done' : 'label-cancelled'}">
              ${s.status === 'hecha' ? 'Hecha' : 'Cancelada'}
            </span>
          </div>
        `).join('');

      return `
        <div class="month-accordion ${idx === 0 ? 'open' : ''}" id="accordion-${monthYear}">
          <div class="month-header" onclick="toggleAccordion('${monthYear}')">
            <div class="month-header-left">
              <span class="month-name">
                ${isCurrentMonth ? '📌 ' : ''}${formatMonthLabel(monthYear)}
              </span>
              <div class="month-badges">
                <span class="badge badge-done">✅ ${done} hecha${done !== 1 ? 's' : ''}</span>
                ${cancelled > 0 ? `<span class="badge badge-cancelled">❌ ${cancelled} cancelada${cancelled !== 1 ? 's' : ''}</span>` : ''}
              </div>
            </div>
            <span class="month-chevron">▼</span>
          </div>
          <div class="month-body">
            ${sessionItems}
          </div>
        </div>
      `;
    }).join('');

  } catch (err) {
    console.error(err);
    container.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">⚠️</div>
        <p>Error al cargar el historial.<br>Verifica tu conexión y configuración de Supabase.</p>
      </div>`;
  }
}

function toggleAccordion(monthYear) {
  const acc = document.getElementById(`accordion-${monthYear}`);
  acc.classList.toggle('open');
}

// ------- Toast -------
function showToast(msg, isError = false) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.className = 'toast' + (isError ? ' error' : '');
  setTimeout(() => toast.classList.add('show'), 10);
  setTimeout(() => toast.classList.remove('show'), 3500);
}

// ------- Observaciones / Todo List -------
function setupTodo() {
  const addBtn = document.getElementById('todo-add-btn');
  const input = document.getElementById('todo-input');

  addBtn.addEventListener('click', addTodo);
  input.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
      addTodo();
    }
  });
}

async function loadTodos() {
  const container = document.getElementById('todo-list');
  if (!db) {
    container.innerHTML = '<li class="todo-empty">Configura Supabase para usar observaciones.</li>';
    return;
  }

  try {
    const { data, error } = await db
      .from('observations')
      .select('*')
      .order('created_at', { ascending: false });

    if (error) throw error;

    if (!data || data.length === 0) {
      container.innerHTML = '<li class="todo-empty">No hay observaciones registradas.</li>';
      return;
    }

    container.innerHTML = data.map(item => `
      <li class="todo-item" id="todo-item-${item.id}">
        <div class="todo-item-left">
          <input 
            type="checkbox" 
            class="todo-checkbox" 
            ${item.is_completed ? 'checked' : ''} 
            onclick="toggleTodo('${item.id}', ${item.is_completed})"
            aria-label="Marcar como completado"
          />
          <span class="todo-text">${item.content}</span>
        </div>
        <button class="todo-delete-btn" onclick="deleteTodo('${item.id}')" aria-label="Eliminar observación">
          🗑️
        </button>
      </li>
    `).join('');

  } catch (err) {
    console.error(err);
    container.innerHTML = '<li class="todo-empty">Error al cargar observaciones.</li>';
  }
}

async function addTodo() {
  const input = document.getElementById('todo-input');
  const content = input.value.trim();
  if (!content) return;

  if (!db) {
    showToast('⚠️ Configura Supabase primero.', true);
    return;
  }

  const addBtn = document.getElementById('todo-add-btn');
  addBtn.disabled = true;

  try {
    const { error } = await db
      .from('observations')
      .insert([{ content, is_completed: false }]);

    if (error) throw error;

    input.value = '';
    showToast('✅ Observación añadida');
    await loadTodos();

  } catch (err) {
    console.error(err);
    showToast('Error al añadir observación.', true);
  } finally {
    addBtn.disabled = false;
  }
}

async function toggleTodo(id, currentStatus) {
  if (!db) return;

  try {
    const { error } = await db
      .from('observations')
      .update({ is_completed: !currentStatus })
      .eq('id', id);

    if (error) throw error;

    await loadTodos();
  } catch (err) {
    console.error(err);
    showToast('Error al actualizar estado.', true);
  }
}

async function deleteTodo(id) {
  if (!db) return;
  
  if (!confirm('¿Seguro que quieres eliminar esta observación?')) return;

  try {
    const { error } = await db
      .from('observations')
      .delete()
      .eq('id', id);

    if (error) throw error;

    showToast('🗑️ Observación eliminada');
    await loadTodos();
  } catch (err) {
    console.error(err);
    showToast('Error al eliminar.', true);
  }
}

