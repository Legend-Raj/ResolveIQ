const apiBase = 'http://127.0.0.1:8000';

type Ticket = {
  id: number;
  reporter?: string;
  message?: string;
  assignee?: string | null;
  status?: string;
  created_at?: string;
  updated_at?: string;
};

type Message = {
  id: number;
  sender: string;
  message: string;
  created_at?: string;
};

// --- admin storage helpers ---
function getAdminUsers(): Array<{username:string,email:string,password:string}> {
  try { return JSON.parse(localStorage.getItem('admin_users') || '[]'); }
  catch(e) { return []; }
}
function saveAdminUsers(users: Array<{username:string,email:string,password:string}>){ localStorage.setItem('admin_users', JSON.stringify(users)); }
function findAdmin(identifier: string){ const users = getAdminUsers(); return users.find(u => u.username === identifier || u.email === identifier); }
function setCurrentAdmin(username: string){ localStorage.setItem('current_admin', username); localStorage.setItem('access_token','admin-demo-token-' + username); localStorage.setItem('username', username); }
function clearCurrentAdmin(){ localStorage.removeItem('current_admin'); localStorage.removeItem('access_token'); localStorage.removeItem('username'); }
function getCurrentAdmin(){ return localStorage.getItem('current_admin'); }

// --- UI helpers ---
function $(sel: string){ return document.querySelector(sel); }
function $id(id: string){ return document.getElementById(id); }

function updateAdminUI(){
  const admin = getCurrentAdmin();
  const loginBtn = $id('login-header') as HTMLButtonElement | null;
  const signupBtn = $id('signup-header') as HTMLButtonElement | null;
  const logoutBtn = $id('logout-header') as HTMLButtonElement | null;
  const meta = document.querySelector('.header-actions .meta');
  if(admin){ if(loginBtn) loginBtn.style.display = 'none'; if(signupBtn) signupBtn.style.display = 'none'; if(logoutBtn) logoutBtn.style.display = ''; if(meta) meta.textContent = 'Signed in as ' + admin; }
  else{ if(loginBtn) loginBtn.style.display = ''; if(signupBtn) signupBtn.style.display = ''; if(logoutBtn) logoutBtn.style.display = 'none'; if(meta) meta.textContent = 'Manage incoming tickets'; }
}

// --- inject admin modals ---
const adminHtml = `
<div id="admin-login-modal-backdrop" class="modal-backdrop" style="display:none">
  <div class="modal" role="dialog" aria-modal="true">
    <h3>Admin sign in</h3>
    <div class="hint">Use admin username or email + password</div>
    <div class="field"><label>Username or email<input id="admin-modal-username" type="text" autocomplete="username" /></label></div>
    <div class="field"><label>Password<input id="admin-modal-password" type="password" autocomplete="current-password" /></label></div>
    <div class="actions"><button id="admin-modal-cancel" class="btn secondary">Cancel</button><button id="admin-modal-login" class="btn">Login</button></div>
  </div>
</div>

<div id="admin-signup-modal-backdrop" class="modal-backdrop" style="display:none">
  <div class="modal" role="dialog" aria-modal="true">
    <h3>Create admin account</h3>
    <div class="hint">This demo stores admin credentials locally (not secure).</div>
    <div class="field"><label>Username<input id="admin-su-username" type="text" autocomplete="username" /></label></div>
    <div class="field"><label>Email<input id="admin-su-email" type="email" autocomplete="email" /></label></div>
    <div class="field"><label>Password<input id="admin-su-password" type="password" autocomplete="new-password" /></label></div>
    <div class="field"><label>Confirm password<input id="admin-su-password2" type="password" /></label></div>
    <div class="actions"><button id="admin-su-cancel" class="btn secondary">Cancel</button><button id="admin-su-done" class="btn">Create admin</button></div>
  </div>
</div>`;

document.body.insertAdjacentHTML('beforeend', adminHtml);

const adminLoginBackdrop = $id('admin-login-modal-backdrop') as HTMLElement;
const adminSignupBackdrop = $id('admin-signup-modal-backdrop') as HTMLElement;

function openAdminLogin(prefill?: string){ if(adminLoginBackdrop){ adminLoginBackdrop.style.display = 'block'; const m = $id('admin-modal-username') as HTMLInputElement; if(prefill) m.value = prefill; setTimeout(()=>m.focus(),10); } }
function closeAdminLogin(){ if(adminLoginBackdrop) adminLoginBackdrop.style.display = 'none'; }
function openAdminSignup(){ if(adminSignupBackdrop) adminSignupBackdrop.style.display = 'block'; setTimeout(()=>{ const el = $id('admin-su-username') as HTMLInputElement; el && el.focus(); },10); }
function closeAdminSignup(){ if(adminSignupBackdrop) adminSignupBackdrop.style.display = 'none'; }

// --- admin login/signup handlers ---
($id('admin-modal-cancel') as HTMLButtonElement).addEventListener('click', closeAdminLogin);
($id('admin-modal-login') as HTMLButtonElement).addEventListener('click', ()=>{
  const id = ($id('admin-modal-username') as HTMLInputElement).value.trim();
  const pw = ($id('admin-modal-password') as HTMLInputElement).value;
  if(!id || !pw){ alert('Please enter username/email and password'); return; }
  const u = findAdmin(id);
  if(!u || u.password !== pw){ alert('Invalid admin credentials'); return; }
  setCurrentAdmin(u.username); updateAdminUI(); closeAdminLogin();
});

($id('admin-su-cancel') as HTMLButtonElement).addEventListener('click', closeAdminSignup);
($id('admin-su-done') as HTMLButtonElement).addEventListener('click', ()=>{
  const username = ($id('admin-su-username') as HTMLInputElement).value.trim();
  const email = ($id('admin-su-email') as HTMLInputElement).value.trim();
  const pw = ($id('admin-su-password') as HTMLInputElement).value;
  const pw2 = ($id('admin-su-password2') as HTMLInputElement).value;
  if(!username || !email || !pw){ alert('Please fill all fields'); return; }
  if(pw !== pw2){ alert('Passwords do not match'); return; }
  const users = getAdminUsers();
  if(users.find(x=>x.username===username)){ alert('Username already exists'); return; }
  if(users.find(x=>x.email===email)){ alert('Email already registered'); return; }
  users.push({username, email, password: pw});
  saveAdminUsers(users);
  setCurrentAdmin(username); updateAdminUI(); closeAdminSignup(); alert('Admin account created and signed in');
});

// header wiring
const loginBtn = $id('login-header');
const signupBtn = $id('signup-header');
const logoutBtn = $id('logout-header');
const homeBtn = $id('home-header');
const chatbotBtn = $id('chatbot-header');
const adminBtn = $id('admin-header');

if(loginBtn){ loginBtn.addEventListener('click', (e)=>{ e.preventDefault(); openAdminLogin(); }); }
if(signupBtn){ signupBtn.addEventListener('click', (e)=>{ e.preventDefault(); openAdminSignup(); }); }
if(logoutBtn){ logoutBtn.addEventListener('click', ()=>{ clearCurrentAdmin(); updateAdminUI(); alert('Admin signed out'); }); }
if(homeBtn) homeBtn.addEventListener('click', ()=>{ window.location.href = '/index.html'; });
if(chatbotBtn) chatbotBtn.addEventListener('click', ()=>{ window.location.href = '/chatbot.html'; });
if(adminBtn) adminBtn.addEventListener('click', ()=>{ window.location.href = '/agent.html'; });

updateAdminUI();

// backend health check for admin page
async function checkBackendAdmin(){
  try{
    const r = await fetch(apiBase + '/openapi.json', {cache:'no-store'});
    const badge = document.querySelector('.status-badge') as HTMLElement | null;
    if(r.ok && badge){ badge.textContent = 'Online'; badge.classList.remove('offline'); badge.classList.add('online'); return true; }
  }catch(e){ }
  const badge = document.querySelector('.status-badge') as HTMLElement | null;
  if(badge){ badge.textContent = 'Offline'; badge.classList.remove('online'); badge.classList.add('offline'); }
  return false;
}
setInterval(checkBackendAdmin, 5000);
checkBackendAdmin();

// --- ticket logic ---
const ticketsDiv = $id('tickets-table') as HTMLDivElement;

async function loadTickets(){
  if(!ticketsDiv) return;
  ticketsDiv.innerHTML = '<div class="loading">Loading...</div>';
  const token = localStorage.getItem('access_token');
  const headers: Record<string,string> = token ? {'Authorization':'Bearer ' + token} : {};
  try{
    const res = await fetch(apiBase + '/tickets', {headers});
    if(!res.ok){ ticketsDiv.innerHTML = '<div class="loading">Error loading tickets</div>'; return; }
    const list: Ticket[] = await res.json();
    ticketsDiv.innerHTML = '';
    list.reverse().forEach(t => {
      const row = document.createElement('div');
      row.className = 'ticket-row';
      const initials = (t.reporter || 'U').split(/[_\-\.\s]/).map(s=>s[0]||'').slice(0,2).join('').toUpperCase();
      const subject = (t.message || '').split('\n')[0].slice(0,60);
      const assignee = t.assignee || 'Unassigned';
      const status = t.status || 'open';
      const last = t.updated_at || t.created_at || 'just now';
      row.innerHTML = `
        <div class="c avatar">${initials}</div>
        <div class="c requester"><div class="name">${t.reporter}</div><div class="email small">${t.reporter}@example.com</div></div>
        <div class="c subject">${subject}</div>
        <div class="c assignee">${assignee}</div>
        <div class="c status"><span class="status-badge ${status}">${status.charAt(0).toUpperCase()+status.slice(1)}</span></div>
        <div class="c last small">${last}</div>
        <div class="c actions"><button data-id="${t.id}" class="view btn secondary">Open</button></div>
      `;
      ticketsDiv.appendChild(row);
    });
  }catch(e){ ticketsDiv.innerHTML = '<div class="loading">Error contacting backend</div>'; console.error('Failed to load tickets', e); }
}

ticketsDiv.addEventListener('click', async (ev)=>{
  const target = ev.target as HTMLElement;
  const b = target.closest('button.view') as HTMLButtonElement | null;
  if(!b) return;
  const tid = b.dataset.id;
  const w = window.open('', '_blank', 'width=700,height=600');
  if(!w) return;
  w.document.write(`<html><head><title>Ticket ${tid}</title><link rel="stylesheet" href="agent.css"></head><body><h3>Ticket ${tid}</h3><div id="content">Loading...</div></body></html>`);

  const token = localStorage.getItem('access_token');
  const headers: Record<string,string> = token ? {'Authorization':'Bearer '+token} : {};
  const ticketRes = await fetch(apiBase + '/tickets/' + tid, {headers});
  const ticket: Ticket = await ticketRes.json();
  const msgsRes = await fetch(apiBase + '/tickets/' + tid + '/messages', {headers});
  const msgs: Message[] = await msgsRes.json();
  const content = w.document.getElementById('content') as HTMLElement;
  content.innerHTML = `<div><strong>Reporter:</strong> ${ticket.reporter}</div><div><strong>Status:</strong> ${ticket.status}</div><div style="margin-top:8px"><strong>Messages</strong></div>`;
  msgs.forEach(m => {
    const d = w.document.createElement('div');
    d.className = 'msg ' + (m.sender.startsWith('agent') ? 'agent' : 'user');
    d.textContent = `${m.sender}: ${m.message}`;
    content.appendChild(d);
  });

  const form = w.document.createElement('div');
  form.innerHTML = `<div style="margin-top:12px"><input id="reply" style="width:70%" placeholder="Type reply..." /><button id="send">Send</button> <button id="resolve">Resolve</button></div>`;
  content.appendChild(form);
  w.document.getElementById('send')!.addEventListener('click', async ()=>{
    const sender = (localStorage.getItem('username') || 'agent');
    const message = (w.document.getElementById('reply') as HTMLInputElement).value;
    if(!message) return;
    await fetch(apiBase + `/tickets/${tid}/messages`, {method:'POST', headers:{'Content-Type':'application/json', 'Authorization': 'Bearer '+token}, body: JSON.stringify({message})});
    const d = w.document.createElement('div'); d.className='msg agent'; d.textContent = sender+': '+message; content.appendChild(d);
    (w.document.getElementById('reply') as HTMLInputElement).value='';
  });
  w.document.getElementById('resolve')!.addEventListener('click', async ()=>{
    await fetch(apiBase + `/tickets/${tid}`, {method:'PATCH', headers:{'Content-Type':'application/json', 'Authorization': 'Bearer '+token}, body: JSON.stringify({status:'resolved'})});
    alert('Marked resolved');
    w.close();
  });
});

($id('refresh') as HTMLElement | null)?.addEventListener('click', loadTickets);
loadTickets();
