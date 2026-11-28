import { EncounterStudio } from './encounters.js';
import { CreationStudio } from './studio.js';
import { SessionStudio } from './sessions.js';
import { jutsuDefaults, jutsuOptions, sourceLink, sourceBadge, selectionNotice, summaryHtml, descriptionHtml, localizeJutsus } from './jutsus.js';
const $ = (s, root = document) => root.querySelector(s);
const $$ = (s, root = document) => [...root.querySelectorAll(s)];
const esc = value => String(value ?? '').replace(/[&<>"']/g, x => ({
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;'
} [x]));
const sign = n => Number.isFinite(Number(n)) ? (Number(n) >= 0 ? `+${Number(n)}` : String(Number(n))) : '—';
const clone = x => structuredClone(x);
const fold = x => String(x ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const attrNames = {
  str: 'Força',
  dex: 'Destreza',
  con: 'Constituição',
  int: 'Inteligência',
  wis: 'Sabedoria',
  cha: 'Carisma'
};
const attrShort = {
  str: 'FOR',
  dex: 'DES',
  con: 'CON',
  int: 'INT',
  wis: 'SAB',
  cha: 'CAR'
};
const classNames = {
  Minion: 'Lacaio',
  Standard: 'Padrão',
  Elite: 'Elite',
  Solo: 'Chefe solo'
};
const factionNames = {
  'Leaf Shinobi': 'Vila da Folha',
  'Sand Shinobi': 'Vila da Areia',
  'Earth Shinobi': 'Vila da Pedra',
  'Cloud Shinobi': 'Vila da Nuvem',
  'Mist Shinobi': 'Vila da Névoa',
  'Grass Shinobi': 'Vila da Grama',
  'Sound Shinobi': 'Vila do Som',
  'Waterfall Shinobi': 'Vila da Cachoeira',
  'Rain Shinobi': 'Vila da Chuva',
  'Snow Shinobi': 'Vila da Neve',
  'Factionless': 'Sem afiliação',
  'Bandit': 'Bandidos',
  'Akatsuki Subordinate': 'Subordinado da Akatsuki',
  'Kara Subordinate': 'Subordinado da Kara',
  'Iron Samurai': 'Samurai do Ferro'
};
const defaults = {
  ...jutsuDefaults,
  level: 8,
  rank: 'Auto',
  class: 'Standard',
  role: 'Lurker',
  clan: 'Uchiha',
  faction: 'Leaf Shinobi',
  element: 'Auto',
  armor: 'Leve',
  attitude: 'Hostil',
  kind: 'combat',
  players: 4,
  complexity: 2,
  name: '',
  iconic: false
};
const state = {
  meta: null,
  config: {
    ...defaults
  },
  locks: new Set(['level', 'class']),
  npc: null,
  saved: [],
  tab: 'sheet',
  page: 'creator',
  dirty: true,
  busy: false,
  catalogue: {
    kind: 'jutsu',
    q: '',
    rank: '',
    group: '',
    page: 1
  },
  catalogData: null,
  libraryQuery: '',
  libraryClass: '',
  favorites: false
};
let lastRoll = null,
  catalogRequest = 0,
  searchTimer = null,
  deletedNpc = null,
  draftTimer = null,
  previousDraft = null,
  revision = 0;

async function api(path, data, method) {
  let response;
  try {
    response = await fetch(`/api/${path}`, {
      method: method || (data === undefined ? 'GET' : 'POST'),
      headers: data === undefined ? {} : {
        'Content-Type': 'application/json'
      },
      body: data === undefined ? undefined : JSON.stringify(data)
    });
  } catch {
    throw Error('O servidor local não respondeu. Abra INICIAR_CRIADOR.bat e tente novamente.');
  }
  const result = await response.json();
  if (!response.ok) throw Error(result.error || 'Não foi possível concluir a operação.');
  return result;
}

function toast(message, error = false, action = null) {
  if (error && $('#modal').open) {
    $('.modal-error')?.remove();
    const alert = document.createElement('p');
    alert.className = 'notice warn modal-error';
    alert.setAttribute('role', 'alert');
    alert.textContent = message;
    $('.modal-body').prepend(alert);
    $('.modal-body').scrollTop = 0;
  }
  const el = document.createElement('div');
  el.className = `toast${error?' error':''}`;
  el.innerHTML = `<span>${esc(message)}</span>${action?`<button data-action="${esc(action.key)}">${esc(action.label)}</button>`:''}`;
  $('#toasts').append(el);
  while ($('#toasts').children.length > 2) $('#toasts').firstElementChild.remove();
  setTimeout(() => el.remove(), action ? 11000 : 5500);
}

function persist() {
  try {
    localStorage.setItem('bingo.draft.v1', JSON.stringify({
      npc: state.npc,
      config: state.config,
      locks: [...state.locks],
      dirty: state.dirty
    }));
  } catch {
    toast('O navegador não guardou o rascunho. Use Salvar para gravar no arquivo local.', true);
  }
}

function markDirty(render = false) {
  revision++;
  state.dirty = true;
  studio.observe('npc',state.npc);
  clearTimeout(draftTimer);
  draftTimer = setTimeout(persist, 250);
  if (render) renderSheet();
  else updateDraftStatus();
}

function updateDraftStatus() {
  const el = $('#draft-status');
  if (el) el.innerHTML = `<span class="status-dot" style="background:${state.dirty?'#c8aa64':'#709366'}"></span>${state.dirty?'Rascunho · autosalvo no navegador':'Salvo no arquivo local'}`;
}

function options(values, selected, labels = {}) {
  return values.map(v => `<option value="${esc(v)}" ${String(selected)===String(v)?'selected':''}>${esc(labels[v]??v)}</option>`).join('');
}

function field(key, label, values, labels = {}, full = false) {
  return `<div class="field ${full?'full':''} ${key==='name'?'name-field':''}"><div class="field-head"><label for="cfg-${key}">${label}</label><button class="lock" type="button" data-action="lock" data-key="${key}" aria-pressed="${state.locks.has(key)}" title="${state.locks.has(key)?'Destravar':'Travar'} ${label} no sorteio" aria-label="${state.locks.has(key)?'Destravar':'Travar'} ${label} no sorteio"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="10" width="12" height="10" rx="2"/><path d="${state.locks.has(key)?'M8 10V6a4 4 0 0 1 8 0v4':'M8 10V6a4 4 0 0 1 8 0'}"/></svg></button></div>${values?`<select id="cfg-${key}" data-config="${key}" ${key==='role'&&state.config.class==='Solo'?'disabled':''}>${options(values,state.config[key],labels)}</select>`:`<input id="cfg-${key}" data-config="${key}" ${key==='name'?'maxlength="90" placeholder="Opcional; sorteado se vazio"':'type="number" min="1" max="30"'} value="${esc(state.config[key])}">`}</div>`;
}

function heading(eyebrow, title, intro, extra = '') {
  return `<div class="page-heading"><div><h1>${title}</h1>${intro?`<p class="intro">${intro}</p>`:''}</div>${extra}</div>`;
}

function renderCreator() {
  if($('#sheet-wrap')) rememberSheet($('#sheet-wrap'));
  const jutsuPanel=$('.config-panel .jutsu-options');
  if(jutsuPanel)ui.jutsus=jutsuPanel.open;
  const advanced = $('.config-panel .advanced');
  if (advanced) ui.advanced = advanced.open;
  const identityOpen = $('.identity-options')?.open || false;
  $('#main').innerHTML = heading('', 'Criar NPC', '') + `
  <div class="creator-grid"><section class="panel config-panel" aria-label="Configurar NPC">
    <div class="section-title"><h2>Personagem</h2></div>
    <div class="segmented" aria-label="Tipo de personagem"><button data-action="kind" data-value="combat" class="${state.config.kind==='combat'?'selected':''}" aria-pressed="${state.config.kind==='combat'}">Combate</button><button data-action="kind" data-value="story" class="${state.config.kind==='story'?'selected':''}" aria-pressed="${state.config.kind==='story'}">Narrativo</button></div>
    <div class="form-grid">
      ${field('name','Nome',null,{},true)}${field('level','Nível')}${field('class','Classe',state.meta.classes,classNames)}
      ${field('role','Função',['Aleatório',...state.meta.roles],state.meta.labels)}${field('clan','Clã / tipo',['Aleatório',...state.meta.clans],{Non_Clan:'Sem clã'})}
    </div>
    <div class="generate-actions"><button class="btn primary" data-action="generate">Gerar NPC</button><button class="btn" data-action="randomize">Sortear tudo</button></div>
    <details class="disclosure identity-options" ${identityOpen?'open':''}><summary>Identidade e natureza</summary><div class="disclosure-body"><div class="form-grid">
      ${field('rank','Rank',['Auto',...state.meta.ranks],{Auto:'Pelo nível'})}${field('attitude','Atitude',['Hostil','Neutro','Aliado'])}
      ${field('faction','Afiliação',['Aleatória',...state.meta.factions],factionNames,true)}${field('element','Natureza',['Auto',...state.meta.elements],{Auto:'Automática'},true)}
    </div><p class="helper">O rank limita os jutsus. Use “Pelo nível” para acompanhar mudanças de nível. O cadeado preserva o valor do campo ao sortear.</p></div></details>
    ${jutsuOptions(state.config)}
    <details class="advanced"><summary>Ajustes de mesa e semente</summary><div class="form-grid">
      ${field('armor','Armadura',['Leve','Média','Pesada'])}
      <div class="field"><label for="cfg-players">Jogadores</label><input id="cfg-players" type="number" min="1" max="10" data-config="players" value="${state.config.players}"></div>
      <div class="field full"><label for="cfg-complexity">Quantidade de recursos</label><select id="cfg-complexity" data-config="complexity">${options([1,2,3],state.config.complexity,{1:'Essencial · fácil de conduzir',2:'Equilibrada · mais possibilidades',3:'Detalhada · mais traços'})}</select></div>
      <div class="field full"><label for="cfg-seed">Semente de geração</label><input id="cfg-seed" maxlength="100" placeholder="Nova a cada geração" value="${esc(ui.seed)}"><p class="helper">Mesma semente + mesmas escolhas = mesmo NPC. Deixe vazio para um novo sorteio.</p></div>
      <label class="check-label field full"><input type="checkbox" data-config="iconic" ${state.config.iconic?'checked':''}> Iconic · adversário excepcional</label>
    </div></details>
    <details class="disclosure preset-options"><summary>Configurações prontas</summary><div class="presets">${[['infiltrator','Infiltrador'],['guardian','Guardião'],['healer','Curandeiro'],['boss','Chefe de missão']].map(([k,n])=>`<button class="preset" data-action="preset" data-key="${k}">${n}</button>`).join('')}</div></details>
    <div class="form-divider"></div><button class="btn wide small" data-action="apply-config">Aplicar ajustes à ficha atual</button><p class="helper">Recalcula os valores e restaura vida e chakra.</p>
  </section><div id="sheet-wrap" class="sheet-wrap"></div></div>`;
  renderSheet();
  $('.config-panel .advanced').open = ui.advanced;
  $('.config-panel .jutsu-options').open = ui.jutsus;
  $('.creator-grid').classList.toggle('sheet-focus',ui.focused);
  studio.decorateCreator();
}

function actionCard(a, index) {
  const manual = a.review === 'manual';
  return `<details class="action-card" ${index===0?'open':''}><summary><div><h4>${esc(a.name)} ${a.rank?`<span class="chip ${manual?'manual':''}">${esc(a.rank)}</span>`:''}</h4><div class="action-meta"><span>${esc(a.type||'Técnica manual')}</span><span>${esc(a.activation||'Consulte a descrição')}</span>${a.cost!=null?`<span>${a.minionFree?'Gratuito · lacaio':`${esc(a.cost)} CP`}</span>`:a.baseCost?`<span>Custo: ${esc(a.baseCost)}</span>`:''}${summaryHtml(a)}${a.attack!=null?`<span>Ataque ${sign(a.attack)}</span>`:''}${a.dc?`<span>CD ${esc(a.dc)} · ${esc(a.save||'')}</span>`:''}</div></div></summary><div class="action-body"><div class="resource-source">${sourceBadge(a)}</div>${manual?'<div class="manual-note">Adição manual · confira pré-requisitos, custo e efeitos antes de usar.</div>':''}${descriptionHtml(a)}${a.range?`<p class="source">Alcance: ${esc(a.range)}${a.damageType?` · ${esc(a.damageType)}`:''}</p>`:''}
    <div class="action-tools">${a.attack!=null?`<button class="btn small" data-action="roll" data-expression="1d20${sign(a.attack)}" data-label="${esc(a.name)} · ataque">◇ Ataque ${sign(a.attack)}</button>`:''}${a.damage?`<button class="btn small" data-action="roll" data-expression="${esc(a.damage)}" data-label="${esc(a.name)} · dano por acerto">◇ ${esc(a.damage)}</button>`:''}${Number(a.cost)>0?`<button class="btn small" data-action="spend-cp" data-index="${index}">${a.sourceKind==='book'?'Gastar custo base':'Usar'} · ${esc(a.cost)} CP</button>`:''}${manual?`<button class="btn small ghost" data-action="remove-action" data-index="${index}">Remover</button>`:''}</div><div class="source">${sourceLink(a)}</div></div></details>`;
}

function traitsHtml() {
  return state.npc.traits.map((t, i) => `<details class="action-card"><summary><div><h4>${esc(t.name)} <span class="chip ${t.review==='manual'?'manual':''}">${esc(t.rank||'Traço')}</span></h4><div class="action-meta"><span>${esc(state.meta.labels[t.role]||t.role||'Manual')}</span><span>${t.review==='manual'?'Revisão da mesa':'Efeito contextual'}</span></div></div></summary><div class="action-body"><p>${esc(t.description)}</p>${t.originalDescription?`<details class="advanced"><summary>Consultar texto original</summary><p>${esc(t.originalDescription)}</p></details>`:''}<div class="source">${sourceLink(t)}</div>${t.review==='manual'?`<button class="btn small ghost" data-action="remove-trait" data-index="${i}">Remover</button>`:''}</div></details>`).join('');
}

function sheetStats() {
  const n = state.npc,
    s = n.stats;
  return `<div class="attribute-grid">${Object.entries(attrShort).map(([key,label])=>`<div class="attribute"><span class="abbr" title="${attrNames[key]}">${label}</span><button class="mod" data-action="roll" data-expression="1d20${sign(s.attributes[key])}" data-label="Teste de ${attrNames[key]}" title="Rolar ${attrNames[key]}">${sign(s.attributes[key])}</button><button class="save ${s.proficientSaves.includes(key)?'proficient':''}" data-action="${n.config.class==='Minion'?'minion-save':'roll'}" data-expression="1d20${sign(s.saves[key])}" data-label="Save de ${attrNames[key]}" title="${s.proficientSaves.includes(key)?'Save proficiente':'Save sem proficiência'}">${n.config.class==='Minion'?'Falha auto.':`Save ${sign(s.saves[key])}`}</button></div>`).join('')}</div>
    <div class="meta-line"><span>Iniciativa <button data-action="roll" data-expression="1d20${sign(s.initiative)}" data-label="Iniciativa"><strong>${sign(s.initiative)}</strong></button></span><span>Proficiência <strong>${sign(s.pb)}</strong></span><span>Deslocamento <strong>${s.speed} pés</strong></span><span>Percepção passiva <strong>${s.passivePerception}</strong></span></div>
    <div class="meta-line" style="padding-top:0">${s.skills.map(k=>`<button data-action="roll" data-expression="1d20${sign(k.bonus)}" data-label="${esc(k.name)}">${esc(k.name)} <strong>${sign(k.bonus)}</strong></button>`).join('')}</div>
    ${n.config.class==='Minion'?'<div class="notice warn">Lacaio: falha automaticamente nos saves, não tem reserva de chakra e pode usar um jutsu gratuito por turno. Acompanhe esse limite na mesa.</div>':''}
    <div class="section-heading"><h3>${n.config.kind==='story'?'Recursos narrativos':'Ações & técnicas'}</h3><div class="toolbar-actions"><button class="btn small ghost" data-action="expand-sheet">Expandir tudo</button><button class="btn small ghost" data-action="manual-action">+ Criar ação</button></div></div>
    ${selectionNotice(n)}
    ${n.actions.length?n.actions.map(actionCard).join(''):'<p class="notice">Este personagem foi criado para interpretação. Adicione uma ação manual se o encontro pedir.</p>'}
    <div class="section-heading"><h3>Traços & habilidades</h3><a class="tiny" href="#catalog" data-open-traits>EXPLORAR CATÁLOGO ↗</a></div>
    ${n.traits.length?traitsHtml():'<p class="helper">Sem traços automáticos nesta configuração.</p>'}
    <div class="section-heading"><h3>Conduzindo o encontro</h3><span class="tiny">NOTAS DO MESTRE</span></div><div class="story-block"><p>${esc(n.tactics)}</p><p class="helper" style="margin-top:10px">${esc(n.retreat)}</p></div>
    <div class="print-only"><h2>História & interpretação</h2>${storyHtml(false)}</div>`;
}

function storyHtml(edit = true) {
  const n = state.npc;
  return `<blockquote class="story-quote">“${esc(n.quote)}”</blockquote><div class="story-grid">${[['appearance','Primeira impressão'],['voice','Como interpretar'],['goal','O que deseja'],['bond','Vínculo'],['secret','O que esconde'],['fear','Seu maior medo'],['hook','Como entra na história']].map(([k,l])=>`<div class="story-block ${k==='hook'?'full':''} ${k==='secret'?'secret-block':''}"><h3>${l}</h3><p>${esc(n[k])}</p></div>`).join('')}</div>${edit?`<div class="note-area"><label for="npc-notes">Seu caderno de campanha</label><textarea id="npc-notes" maxlength="12000" placeholder="Anote encontros, relações e acontecimentos…">${esc(n.notes)}</textarea><p class="helper">Rascunho automático. Use Salvar para atualizar o arquivo local.</p></div>`:`${n.notes?`<div class="story-block" style="margin-top:15px"><h3>Notas da campanha</h3><p>${esc(n.notes)}</p></div>`:''}`}`;
}

function resource(key, label, max, style, buttons) {
  const value = state.npc.combat[key];
  return `<section class="resource ${style}"><div class="resource-head"><span>${label}</span><strong>${value}<small> / ${max}</small></strong></div><div class="meter"><span style="width:${max?Math.min(100,100*value/max):0}%"></span></div><div class="resource-controls"><input type="number" id="amount-${key}" aria-label="Quantidade de ${label}" min="1" max="100000" value="${key==='tenacity'?1:5}">${buttons.map(([op,label])=>`<button class="btn small" data-action="resource" data-key="${key}" data-op="${op}">${label}</button>`).join('')}</div></section>`;
}

function combatHtml() {
  const n = state.npc,
    c = n.combat,
    s = n.stats;
  return `<div class="combat-toolbar"><strong>Rodada ${c.round}</strong><div class="toolbar-actions"><button class="btn small" data-action="next-turn">Iniciar turno próprio</button><button class="btn small ghost" data-action="reset-combat">Restaurar</button></div></div>
  <div class="notice">${s.eliteActions?`${s.eliteActions} Elite Action(s) por rodada, após turnos de personagens jogadores ou aliados deles. `:''}${s.sharedEliteActions?`A mesa dispõe de ${s.sharedEliteActions} ação(ões) adicional(is), compartilhada(s) entre todos os Elites. `:''}${s.tenacity?'Tenacity: até 3 pontos por rolagem no modo Mastery; +2 no início do turno próprio, até o máximo. Em 1 ou 20 natural, recupere +1 manualmente.':'Ações: 1 ação, 1 ação bônus e 1 reação; cada recurso depende do texto da habilidade.'}</div>
  <div class="combat-grid">${resource('hp','PONTOS DE VIDA',s.hp,'health',[['minus','Dano'],['plus','Curar']])}${resource('cp','CHAKRA',s.cp,'chakra',[['minus','Gastar'],['plus','Recuperar']])}${s.tenacity?resource('tenacity','TENACITY',s.tenacity,'tenacity',[['minus','Gastar'],['plus','Recuperar']]):''}<section class="resource"><div class="resource-head"><span>HP TEMPORÁRIO</span><strong>${c.tempHp}</strong></div><p class="helper">Absorve dano primeiro. Um novo valor substitui o anterior.</p><div class="resource-controls" style="margin-top:12px"><input id="amount-tempHp" aria-label="HP temporário" type="number" min="0" max="100000" value="5"><button class="btn small" data-action="temp-hp">Definir</button></div></section></div>
  ${s.gates.length?`<div class="section-heading"><h3>Fase ${c.phase} de 3</h3><button class="btn small" data-action="gate" ${c.phase>=3||c.hp<=0||c.hp>s.gates[c.phase-1]?'disabled':''}>Atravessar gate</button></div><p class="helper">Limiares: ${s.gates.join(' e ')} HP. Um clique resolve uma fase, recupera Tenacity e, se CP = 0, restaura 30% do chakra. Cada jogador consciente com até metade dos próprios HP máximos pode gastar até 2 Hit Dice para se curar. Resolva limpeza de efeitos e transição até iniciativa 0 na mesa.</p>`:''}
  <div class="section-heading"><h3>Condições</h3><span class="tiny">CONTROLE MANUAL</span></div><div class="condition-row"><select id="condition" aria-label="Condição">${options(['Amedrontado','Atordoado','Caído','Cego','Contido','Enfeitiçado','Envenenado','Exausto','Incapacitado','Inconsciente','Invisível','Paralisado','Sangrando','Surdo','Agarrado','Concentrando 1 técnica','Concentrando 2 técnicas'],'')}</select><button class="btn" data-action="add-condition">Adicionar</button></div><div class="conditions">${c.conditions.map((v,i)=>`<button class="condition-pill" data-action="remove-condition" data-index="${i}" title="Remover condição">${esc(v)} ×</button>`).join('')||'<span class="helper">Nenhuma condição registrada.</span>'}</div>
  <div class="section-heading"><h3>Dados & registro</h3><button class="btn small ghost" data-action="custom-roll">Rolar dados</button></div><div class="combat-log">${c.log.map(x=>`<p>${esc(x)}</p>`).join('')||'<p>O registro aparece aqui conforme você usa a ficha.</p>'}</div>`;
}

function calculationsHtml() {
  return `<div class="notice">Mesa 1.0 é um perfil documentado do projeto. Os traços são efeitos contextuais: seus bônus não estão somados à ficha. Consulte os originais e os critérios abaixo.</div>${state.npc.stats.traces.map(t=>`<section class="calculation"><header><strong>${esc(t.name)}</strong><span>${esc(t.result)}</span></header><code>${esc(t.formula)}</code><p class="source">${esc(t.source)}</p></section>`).join('')}<div class="section-heading"><h3>Decisões do perfil</h3><a class="tiny" href="/docs/perfil" target="_blank">LER DOCUMENTO ↗</a></div><p class="notice warn">Clã e afiliação não concedem automaticamente todas as habilidades de seus livros. Class Mods, transformações, domínios e técnicas do catálogo exigem revisão manual. A fonte dos jutsus é escolhida na configuração; Jiraya usa os textos do PDF e Freeform usa modelos personalizados.</p><div class="toolbar-actions" style="margin-top:15px"><button class="btn" data-action="edit-attributes">Editar modificadores</button><a class="btn" href="#rules">Regras e fontes</a></div>`;
}

function renderSheet() {
  const wrap = $('#sheet-wrap');
  if (!wrap) return;
  const restore = rememberSheet(wrap);
  if (!state.npc) {
    wrap.innerHTML = '<div class="empty"><div class="empty-symbol">✧</div><h2>Nenhum NPC aberto</h2><p>Escolha as características ao lado e gere seu primeiro personagem.</p></div>';
    return;
  }
  const n = state.npc,
    s = n.stats,
    c = n.config;
  wrap.innerHTML = `<div class="sheet-toolbar"><span id="draft-status" class="draft-status"></span><div class="toolbar-actions"><button class="btn" data-action="focus-sheet">${ui.focused?'Mostrar configurações':'Modo ficha'}</button><button class="btn" data-action="edit-story">Editar</button><details class="action-menu sheet-menu"><summary class="btn" aria-label="Mais ações da ficha">Mais <span aria-hidden="true">⌄</span></summary><div class="menu-items"><button class="btn" data-action="export">Exportar ficha</button></div></details><button class="btn primary" data-action="save">${n.id?'Salvar alterações':'Salvar NPC'}</button></div></div>
  <article class="sheet" aria-label="Ficha de ${esc(n.name)}"><header class="sheet-header"><div class="sheet-kicker">${c.kind==='story'?'Narrativo':'Combate'} · Nível ${c.level}</div><h2>${esc(n.name)}</h2><p class="sheet-title">${esc(n.title)}</p><p class="sheet-occupation">${esc(n.occupation)} · ${esc(factionNames[c.faction]||c.faction)}</p><div class="rank-stamp"><small>RANK</small><strong>${c.rank}</strong></div><div class="chip-row"><span class="chip">${classNames[c.class]}</span><span class="chip">${esc(state.meta.labels[c.role]||c.role)}</span><span class="chip">${esc(c.clan==='Non_Clan'?'Sem clã':c.clan)}</span><span class="chip">${esc(c.element)}</span><span class="chip">${esc(c.attitude)}</span>${c.iconic?'<span class="chip">Iconic</span>':''}${c.kind==='story'?'<span class="chip">Narrativo</span>':''}</div></header>
  <div class="stats-strip">${[['Vida',s.hp,'HP'],['Chakra',s.cp,'CP'],['Defesa',s.ac,'AC'],['Redução',s.dr,'DR']].map(([l,v,u])=>`<div class="primary-stat"><span>${l}</span><strong>${v}</strong><small>${u}</small></div>`).join('')}</div>
  <div class="sheet-tabs" role="tablist" aria-label="Seções da ficha">${[['sheet','Ficha'],['story','História'],['combat','Combate'],['calculations','Cálculos']].map(([k,l])=>`<button id="tab-${k}" role="tab" aria-selected="${state.tab===k}" aria-controls="sheet-content" tabindex="${state.tab===k?0:-1}" class="${state.tab===k?'active':''}" data-action="tab" data-tab="${k}">${l}</button>`).join('')}</div>
  <div id="sheet-content" role="tabpanel" aria-labelledby="tab-${state.tab}" class="sheet-body">${({sheet:sheetStats,story:storyHtml,combat:combatHtml,calculations:calculationsHtml}[state.tab])()}</div><footer class="sheet-foot"><span>SEMENTE <code>${esc(n.seed)}</code> <button data-action="copy-seed" title="Copiar semente">⧉</button></span><span>MESA 1.0 · ${n.actions.length} AÇÕES · ${n.traits.length} TRAÇOS</span></footer></article>`;
  updateDraftStatus();
  restore();
  studio.decorateSheet();
}

async function generate(randomize = false) {
  if (state.busy) return;
  state.busy = true;
  const seed = $('#cfg-seed')?.value || '';
  $('.config-panel')?.classList.add('loading-overlay');
  try {
    const n = await api('generate', {
      config: state.config,
      seed,
      randomize,
      locks: [...state.locks]
    });
    previousDraft = {
      npc: state.npc,
      config: clone(state.config),
      dirty: state.dirty
    };
    state.npc = n;
    revision++;
    state.dirty = true;
    state.tab = 'sheet';
    if (randomize) {
      state.config = {
        ...n.config,
        rank: state.locks.has('rank') ? state.config.rank : 'Auto',
        name: state.locks.has('name') ? state.config.name : ''
      };
      if (state.config.role === 'Solo') state.config.role = 'Controller';
    }
    persist();
    renderCreator();
    toast(randomize ? 'Novo NPC sorteado.' : 'NPC gerado. Sua ficha está pronta.', false, {
      key: 'undo-generation',
      label: 'Desfazer'
    });
  } finally {
    state.busy = false;
    $('.config-panel')?.classList.remove('loading-overlay');
  }
}
async function save() {
  if (!state.npc) return;
  const current = state.npc,
    version = revision;
  const result = await api('npcs', current);
  if (state.npc === current) {
    if (revision === version) {
      state.npc = result;
      state.dirty = false;
    } else {
      state.npc.id = result.id;
      state.npc.createdAt = result.createdAt;
    }
  }
  persist();
  await refreshLibrary();
  renderSheet();
  toast('NPC salvo no arquivo deste computador.');
}
async function refreshLibrary() {
  state.saved = (await api('npcs')).npcs;
  $('#library-count').textContent = state.saved.length;
}
async function applyConfig() {
  if (!state.npc) return;
  const input = clone(state.npc);
  input.config = {
    ...state.config
  };
  input.config.name = input.name;
  state.npc = await api('recalculate', input);
  markDirty();
  persist();
  renderSheet();
  toast('Ficha recalculada. Reservas restauradas.');
}

function openModal(title, subtitle, body, actions = '') {
  const dialog = $('#modal');
  $('#modal-content').innerHTML = `<div class="modal-head"><div><h2 id="modal-title">${esc(title)}</h2>${subtitle?`<p>${esc(subtitle)}</p>`:''}</div><button class="close" data-action="close-modal" aria-label="Fechar">×</button></div><div class="modal-body">${body}</div>${actions?`<div class="modal-actions">${actions}</div>`:''}`;
  if (!dialog.open) dialog.showModal();
}
const closeModal = () => $('#modal').close();

function editStory() {
  const n = state.npc;
  const fields = [
    ['name', 'Nome', 90],
    ['title', 'Epíteto', 200],
    ['occupation', 'Ocupação', 200],
    ['quote', 'Frase marcante', 1000],
    ['appearance', 'Aparência', 3000],
    ['voice', 'Voz e maneirismos', 3000],
    ['goal', 'Objetivo', 3000],
    ['secret', 'Segredo', 3000],
    ['hook', 'Gancho de encontro', 3000],
    ['fear', 'Medo', 3000],
    ['bond', 'Vínculo', 3000],
    ['tactics', 'Tática de combate', 3000],
    ['retreat', 'Condição de retirada', 3000]
  ];
  openModal('Cada detalhe conta.', 'Edite o personagem e deixe sua marca na história.', `<form id="story-form">${fields.map(([k,l,max])=>`<div class="field"><label for="story-${k}">${l}</label>${max<=200?`<input id="story-${k}" name="${k}" maxlength="${max}" value="${esc(n[k])}" ${k==='name'?'required':''}>`:`<textarea id="story-${k}" name="${k}" maxlength="${max}">${esc(n[k])}</textarea>`}</div>`).join('')}</form>`, `<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-action="save-story">Aplicar alterações</button>`);
}

function editAttributes() {
  const n = state.npc;
  const base = clone(n.config);
  base.iconic = false;
  openModal('Atributos do personagem', 'Edite modificadores base. O bônus de Iconic é aplicado depois.', `<p class="notice warn">Alterar atributos recalcula a ficha e restaura as reservas de combate.</p><form id="attrs-form" class="form-grid">${Object.entries(attrNames).map(([a,l])=>`<div class="field"><label for="attr-${a}">${l}</label><input id="attr-${a}" name="${a}" type="number" min="-5" max="15" required value="${n.config.attributes?.[a]??(n.stats.attributes[a]-(n.config.iconic&&({Striker:'str',Defender:'con',Lurker:'dex',Controller:'int',Supporter:'wis',Solo:'int'}[n.config.role]===a)?1:0))}"></div>`).join('')}</form>`, `<button class="btn ghost" data-action="reset-attributes">Usar tabela</button><button class="btn primary" data-action="save-attributes">Recalcular ficha</button>`);
}

function manualAction() {
  openModal('Uma técnica da sua mesa', 'Crie uma ação livre. Ela será identificada como adição manual.', `<form id="action-form"><div class="field"><label for="action-name">Nome</label><input id="action-name" name="name" required maxlength="120"></div><div class="form-grid"><div class="field"><label for="action-activation">Ativação</label><select id="action-activation" name="activation">${options(['Ação','Ação bônus','Reação','Passiva'],'Ação')}</select></div><div class="field"><label for="action-cost">Custo em CP</label><input id="action-cost" name="cost" type="number" min="0" max="9999" value="0" required></div><div class="field"><label for="action-damage">Dados de dano (opcional)</label><input id="action-damage" name="damage" maxlength="60" placeholder="3d8+4"></div><div class="field"><label for="action-attack">Bônus de ataque (opcional)</label><input id="action-attack" name="attack" type="number" min="-20" max="100"></div></div><div class="field" style="margin-top:14px"><label for="action-description">Efeito completo</label><textarea id="action-description" name="description" required maxlength="12000" placeholder="Alcance, alvos, duração, saves e efeitos…"></textarea></div></form>`, `<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-action="save-action">Adicionar à ficha</button>`);
}

function renderLibrary() {
  const filtersOpen = $('.library-filters')?.open || false;
  const items = studio.libraryItems(state.saved.filter(n => (!state.libraryClass || n.config.class === state.libraryClass) && (!state.favorites || n.favorite) && fold([n.name, n.title, n.config.clan, n.config.faction, n.notes, n.tags, n.campaign].join(' ')).includes(fold(state.libraryQuery))));
  const activeFilters = [state.libraryClass, studio.filters.role, studio.filters.attitude, studio.filters.campaign].filter(Boolean).length;
  $('#main').innerHTML = heading('', 'Meu arquivo', `${state.saved.length} NPCs salvos`, `<div class="toolbar-actions"><button class="btn" data-action="backup">Baixar backup</button><a class="btn primary" href="#creator">Criar NPC</a></div>`) + `
    <div class="filter-bar library-toolbar"><label class="search-field"><input id="library-search" aria-label="Buscar NPCs" placeholder="Buscar nome, clã ou notas" value="${esc(state.libraryQuery)}"></label><button class="btn ${state.favorites?'dark':''}" data-action="favorites" aria-pressed="${state.favorites}">☆ Favoritos</button><details class="library-filters" ${filtersOpen?'open':''}><summary class="btn">Filtros${activeFilters?` · ${activeFilters}`:''} <span aria-hidden="true">⌄</span></summary><div class="filter-fields"><label>Classe<select id="library-class" aria-label="Filtrar por classe">${options(['',...state.meta.classes],state.libraryClass,{'':'Todas as classes',...classNames})}</select></label></div></details></div>
    <div class="library-count-line"><span>${items.length===state.saved.length?'Todos os NPCs':`${items.length} de ${state.saved.length} NPCs`}</span>${activeFilters||state.favorites||state.libraryQuery?'<button class="text-link" data-action="reset-library">Limpar filtros</button>':''}</div>
    ${items.length?`<div class="library-grid npc-list">${items.map(n=>`<article class="npc-card" aria-label="${esc(n.name)}">
      <div class="npc-card-top"><h2><button data-action="open-npc" data-id="${esc(n.id)}" title="Abrir ficha de ${esc(n.name)}">${esc(n.name)}</button></h2><p>${esc(n.title)}</p><span class="tiny">${n.config.kind==='story'?'Narrativo':`Nível ${n.config.level} · ${classNames[n.config.class]}`}</span></div>
      <div class="npc-card-body"><div class="chip-row"><span>${esc(n.config.clan==='Non_Clan'?'Sem clã':n.config.clan)} · ${esc(n.config.attitude)}</span>${n.campaign?`<small title="${esc(n.campaign)}">${esc(n.campaign)}</small>`:''}</div><div class="card-stats">${n.config.kind==='story'?'':`<span><strong>${n.stats.hp}</strong> HP</span><span><strong>${n.stats.cp}</strong> CP</span><span><strong>${n.stats.ac}</strong> AC</span>`}</div>
      <div class="card-actions"><button class="favorite ${n.favorite?'on':''}" data-action="favorite" data-id="${esc(n.id)}" aria-label="${n.favorite?'Remover dos':'Adicionar aos'} favoritos: ${esc(n.name)}" aria-pressed="${!!n.favorite}">${n.favorite?'★':'☆'}</button><details class="action-menu"><summary class="btn small ghost" aria-label="Ações de ${esc(n.name)}">•••</summary><div class="menu-items"><button class="btn" data-action="duplicate" data-id="${esc(n.id)}">Duplicar NPC</button><button class="btn danger" data-action="delete" data-id="${esc(n.id)}">Excluir NPC</button></div></details></div></div>
    </article>`).join('')}</div>`:`<div class="empty"><h2>${state.saved.length?'Nenhum NPC encontrado':'Seu arquivo está vazio'}</h2><p>${state.saved.length?'Tente outro nome ou limpe os filtros.':'Importe um arquivo JSON pelo botão no topo ou crie um NPC.'}</p><a class="btn primary" href="#creator">Criar NPC</a></div>`}`;
  studio.decorateLibrary();
}

function renderCatalog() {
  const c = state.catalogue;
  $('#main').innerHTML = heading('POSSIBILIDADES PARA A SUA MESA', 'Catálogo de técnicas', 'Consulte os 1.413 jutsus de Jutsus-Jiraya.pdf e os traços dos adversários.') + `<div class="catalog-tabs" aria-label="Catálogos">${[['jutsu','Jutsus · Jiraya',state.meta.counts.jutsus],['trait','Traços · Pack 1',state.meta.counts.traits],['legacy','Traços · Planilha',state.meta.counts.legacyTraits]].map(([k,l,count])=>`<button data-action="catalog-kind" data-kind="${k}" class="${c.kind===k?'selected':''}" aria-pressed="${c.kind===k}">${l}<span>${count.toLocaleString('pt-BR')}</span></button>`).join('')}</div><div class="notice warn" style="margin-bottom:20px">Versão em português com tradução assistida; o original em inglês fica abaixo de cada descrição. O resumo usa o efeito base (REF = Destreza). Confira os pré-requisitos antes de adicionar à ficha.</div><div class="filter-bar"><label class="search-field"><input id="catalog-search" aria-label="Buscar no catálogo" value="${esc(c.q)}" placeholder="Nome, disciplina, clã ou palavra-chave…"></label><select id="catalog-rank" aria-label="Filtrar por rank">${options(['','E',...state.meta.ranks],c.rank,{'':'Todos os ranks'})}</select><select id="catalog-group" aria-label="Filtrar por categoria">${options(['',...(c.kind==='trait'?state.meta.roles:c.kind==='jutsu'?['Ninjutsu','Genjutsu','Taijutsu','Bukijutsu']:['General','Role','Clan','Class','Affiliation'])],c.group,{'':'Todas as categorias',...state.meta.labels})}</select></div><div id="catalog-results"><p class="helper">Consultando o arquivo…</p></div>`;
  loadCatalog().catch(e => toast(e.message, true));
}
async function loadCatalog() {
  const request = ++catalogRequest,
    c = state.catalogue,
    result = await api(`catalog?${new URLSearchParams(c)}`);
  if (request !== catalogRequest || state.page !== 'catalog') return;
  state.catalogData = result;
  $('#catalog-results').innerHTML = result.items.length ? `<div class="catalog-grid">${result.items.map((x,i)=>`<button class="catalog-card" data-action="catalog-detail" data-index="${i}"><span class="chip">${esc(x.rank_normalizado||x.rank||'Especial')}</span><h3>${esc(x.nome_pt||x.nome)}</h3>${summaryHtml({quickSummary:x.resumo})}<span class="catalog-description">${esc(x.descricao_pt||x.descricao||x.descricao_original||'Consulte o texto completo.')}</span><span class="tiny">${esc(x.role?state.meta.labels[x.role]:x.classificacao_original||x.grupo||x.tipo||'TRAÇO')} ↗</span></button>`).join('')}</div><div class="pagination"><span>${result.total.toLocaleString('pt-BR')} resultado(s) · página ${result.page} de ${result.pages}</span><div class="toolbar-actions"><button class="btn" data-action="catalog-page" data-delta="-1" ${result.page<=1?'disabled':''}>← Anterior</button><button class="btn" data-action="catalog-page" data-delta="1" ${result.page>=result.pages?'disabled':''}>Próxima →</button></div></div>` : '<div class="empty"><h2>Nenhum resultado.</h2><p>Experimente o nome em português ou inglês, ou remova um filtro.</p></div>';
}

function catalogDetail(i) {
  const x=state.catalogData.items[i], isJ=state.catalogue.kind==='jutsu';
  const body=isJ?`<div class="meta-line"><span>Custo <strong>${esc(x.custo_pt||x.custo)}</strong></span>${summaryHtml({quickSummary:x.resumo})}<span>Ativação <strong>${esc(x.tempo_conjuracao_pt||x.tempo_conjuracao)}</strong></span><span>Alcance <strong>${esc(x.alcance_pt||x.alcance)}</strong></span><span>Duração <strong>${esc(x.duracao_pt||x.duracao)}</strong></span></div><p class="source">Componentes: ${esc(x.componentes)}<br>Palavras-chave: ${esc(x.keywords)}</p>${descriptionHtml({description:[x.descricao_pt||x.descricao,x.upcast_pt||x.upcast].filter(Boolean).join('\n\n'),originalName:x.nome,originalDescription:x.texto_original,translationVersion:x.descricao_pt?'pt-1':null,translationMethod:'Tradução automática local com glossário; revisão pontual.'})}`:`<div class="original-text">${esc(x.descricao||x.descricao_original||'Sem descrição.')}</div>`;
  openModal(x.nome_pt||x.nome,`${x.rank_normalizado||x.rank||'Especial'} · ${x.role||x.classificacao_original||x.grupo||'Catálogo'}`,`<div class="notice warn">Escolha manual. Confira os requisitos e o texto completo antes de usar. Nenhum bônus será aplicado aos cálculos.</div>${body}<p class="source">${sourceLink(x)}</p>`,`<button class="btn" data-action="close-modal">Fechar</button><button class="btn primary" data-action="catalog-add" data-index="${i}" ${state.npc?'':'disabled'}>${state.npc?'Adicionar à ficha atual':'Crie um NPC primeiro'}</button>`);
}

async function catalogAdd(i) {
  const x = state.catalogData.items[i],
    isJ = state.catalogue.kind === 'jutsu';
  const dest = isJ ? 'actions' : 'traits';
  if (state.npc[dest].some(t => t.id === x.id)) {
    toast('Este item já está na ficha.');
    return;
  }
  let warnings=[];
  if(isJ){
    const result=await api('jutsu/action',{npc:state.npc,id:x.id});
    state.npc.actions.push(result.action);warnings=result.warnings;
  } else state.npc[dest].push({
    id: x.id,
    name: x.nome,
    type: x.classificacao_original || x.grupo || 'Traço',
    rank: x.rank_normalizado || x.rank,
    role: x.role || '',
    activation: x.tempo_conjuracao || 'Consulte o texto',
    range: x.alcance || '',
    description: [x.descricao || x.descricao_original, isJ ? `Custo original: ${x.custo}\nComponentes: ${x.componentes}\nDuração: ${x.duracao}\nKeywords: ${x.keywords}` : '', x.upcast ? `Upcast: ${x.upcast}` : ''].filter(Boolean).join('\n\n'),
    source: x.pdf_page ? `Pack 1, PDF ${x.pdf_page}` : x.fonte,
    sourcePage: x.pdf_page || null,
    review: 'manual'
  });
  markDirty();
  persist();
  closeModal();
  toast(warnings.length?`Adicionado como escolha manual. ${warnings.join(' ')}`:'Adicionado à ficha atual. Revise antes de usar.', false, {
    key: 'go-creator',
    label: 'Ver ficha'
  });
}

function renderRules() {
  $('#main').innerHTML = heading('A BASE DE CADA ENCONTRO', 'Regras claras. Escolhas conscientes.', 'Veja o que o gerador calcula, de onde vêm os dados e quais decisões pertencem à sua mesa.') + `<div class="rules-grid"><section class="panel rules-panel"><div class="eyebrow">PERFIL ATIVO · MESA 1.0</div><h2>Um método consistente para criar.</h2><p>Os materiais fornecidos têm versões e fórmulas diferentes. Este perfil combina a base numérica da planilha com as classes, tabelas de dano e traços do Pack 1, usando decisões documentadas para resolver lacunas.</p><table class="rules-table"><tbody>${[
['Base numérica','Níveis 1–30; Elite a partir de 3, Solo a partir de 5. Atributos por tabela e prioridade tática. Rank automático: D 1–4, C 5–8, B 9–12, A 13–16, S 17–30.'],
['Vida e chakra','Fórmula do Bingo, coeficientes de função da planilha, ajustes de classe e Iconic do Pack. Os detalhes aparecem em Cálculos. Lacaio: 10 + nível HP, 0 CP.'],
['Técnicas automáticas','Jutsus de Jutsus-Jiraya.pdf: nome e descrição em português, original abaixo e resumo ao lado do custo. Seleção por limite de rank do perfil, natureza, disciplina e opções de treinamento/equipamento. Ataque básico do perfil exibido separadamente. Freeform é opcional e personalizado.'],
['Traços','117 traços do Pack 1 (D a S) resumidos em português, com texto original acessível. O teto de rank é o mesmo dos jutsus: a maioria fica no teto, e nenhum fica dois ranks abaixo quando há opção mais próxima (revisão de 18/10/2026). A quantidade é uma escolha de complexidade deste perfil. Efeitos contextuais são resolvidos na mesa.'],
['Clã e afiliação','Servem como identidade; apenas ajustes numéricos explicitamente implementados entram na ficha. Habilidades de clã e afiliação não são concedidas em bloco.'],
['Chefes e Tenacity','Elite e Solo usam os recursos do Pack. Ações extras ficam reservadas a hostis neste perfil. O contador auxilia o mestre; condições, reações e efeitos exigem resolução na mesa.'],
['Jutsus do catálogo','1.413 técnicas extraídas das 341 páginas do Jiraya, com link direto à página, descrição e upcast em português e originais consultáveis. Custos especiais exigem escolha manual. Os efeitos não são executados pela plataforma.'],
['Encontros','O criador de encontros calcula PAL, TEL e REL pelo Kage Guide, com grupo, dificuldade, composição e orçamento auditáveis.'],
['Escolhas avançadas','Poderes de Class Mods, transformações, domínios e Hard Mode continuam manuais. O tier de Class Mod pode ajustar o orçamento de encontros.']
].map(([a,b])=>`<tr><td>${a}</td><td>${b}</td></tr>`).join('')}</tbody></table><a class="btn dark" href="/docs/perfil" target="_blank" style="margin-top:22px">Ler especificação completa do perfil ↗</a><div class="notice">Os textos narrativos são originais e fictícios. O aplicativo não se apresenta como uma edição oficial unificada de Naruto 5e.</div></section><aside class="panel rules-panel"><h2>Na estante.</h2>${[['/source/jiraya','Jutsus · Jiraya','1.413 técnicas · 341 páginas'],['/docs/jutsus','Como os jutsus são escolhidos','Filtros, fontes e atualização de fichas'],['/source/pack','Adversaries · Pack 1','Classes, Freeform, Roles e Role Traits · 29 páginas'],['/source/bingo','Bingo Book','Adversários e construção · 70 páginas'],['/source/kage','Kage Guide','Orientações do mestre · 81 páginas'],['/docs/guia','Guia de criação de NPCs','Pesquisa completa dos materiais fornecidos'],['/docs/divergencias','Divergências e lacunas','Diferenças entre versões e decisões pendentes'],['/docs/opcoes','Opções de campanha','Módulos adicionais e regras opcionais']].map(([url,title,sub])=>`<a class="source-link" href="${url}" target="_blank">${title} ↗<small>${sub}</small></a>`).join('')}<h2 style="margin-top:28px">Seu arquivo é seu.</h2><p>Fichas salvas ficam em <strong>dados/bingo.sqlite3</strong>. O rascunho fica neste navegador. Exporte um backup JSON no Meu arquivo para transportar ou preservar os personagens.</p><p>Sem conta, sem serviços externos e sem envio de fichas para a internet.</p></aside></div>`;
}

function download(content, filename, type = 'application/json') {
  const url = URL.createObjectURL(new Blob([content], {
    type
  }));
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function filename(n = state.npc) {
  return fold(n.name).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'npc';
}

function markdown(n) {
  const c = n.config,
    s = n.stats;
  return `# ${n.name}\n\n*${n.title}*\n\n${n.occupation} · ${factionNames[c.faction]||c.faction}\n\n- Perfil: Mesa 1.0 (composição do projeto)\n- Nível ${c.level} · Rank ${c.rank} · ${classNames[c.class]} · ${state.meta.labels[c.role]}\n- Clã: ${c.clan} · Natureza: ${c.element} · Atitude: ${c.attitude}\n- Semente: ${n.seed}\n- Campanha: ${n.campaign||'—'}\n- Tags: ${n.tags||'—'}\n\n## Ficha\n\nHP **${s.hp}** · CP **${s.cp}** · AC **${s.ac}** · DR **${s.dr}**\n\n| Atributo | Modificador | Save |\n|---|---:|---:|\n${Object.keys(attrNames).map(k=>`| ${attrNames[k]} | ${sign(s.attributes[k])} | ${c.class==='Minion'?'Falha automática':sign(s.saves[k])} |`).join('\n')}\n\nIniciativa ${sign(s.initiative)} · Proficiência ${sign(s.pb)} · Velocidade ${s.speed} pés · Tenacity ${s.tenacity}\n\nElite Actions ${s.eliteActions} · Adicionais compartilhadas entre Elites ${s.sharedEliteActions}\n\n## Ações\n\n${n.actions.map(a=>`### ${a.name}${a.rank?` · ${a.rank}`:''}\n\n${a.activation}${a.cost!=null?` · ${a.cost} CP`:''}${a.quickSummary?` · ${a.quickSummary.label}`:''}${a.attack!=null?` · Ataque ${sign(a.attack)}`:''}${a.dc?` · CD ${a.dc} (${a.save})`:''}\n\nAlcance: ${a.range||'Consulte o texto'}\n\n${a.description}${a.originalDescription?`\n\n#### Texto original · ${a.originalName}\n\n${a.originalDescription}`:''}\n\nFonte: ${a.source}. ${a.review==='manual'?'**Revisão manual necessária.**':''}`).join('\n\n')}\n\n## Traços\n\n${n.traits.map(t=>`### ${t.name} · ${t.rank||''}\n\n${t.description}\n\nFonte: ${t.source}. Efeito contextual; aplicar na mesa.`).join('\n\n')}\n\n## História\n\n> ${n.quote}\n\n${[['appearance','Aparência'],['voice','Interpretação'],['goal','Objetivo'],['bond','Vínculo'],['secret','Segredo'],['fear','Medo'],['hook','Gancho'],['tactics','Tática'],['retreat','Retirada'],['notes','Notas']].map(([k,l])=>`### ${l}\n\n${n[k]||'—'}`).join('\n\n')}\n\n## Cálculos\n\n${s.traces.map(t=>`- **${t.name}: ${t.result}** — ${t.formula}. Fonte: ${t.source}.`).join('\n')}\n\nPerfil Mesa 1.0: leia criador/PERFIL_MESA_1.md. Jutsus: ${c.jutsuSource==='jiraya'?'Jutsus-Jiraya.pdf':'Freeform personalizado'}. Seleção e quantidades seguem escolhas do projeto; efeitos do livro são resolvidos na mesa. Recursos manuais exigem revisão.\n`;
}

function exportModal() {
  openModal('Pronto para a sua mesa.', 'Escolha como levar este personagem para a sessão.', `<div class="export-grid"><button class="export-option" data-action="export-json"><span class="export-symbol">{ }</span><span><strong>Ficha JSON</strong><small>Importe de volta e continue editando.</small></span></button><button class="export-option" data-action="export-md"><span class="export-symbol">M↓</span><span><strong>Documento Markdown</strong><small>Ficha, história, ações, traços e cálculos.</small></span></button><button class="export-option" data-action="print"><span class="export-symbol">▤</span><span><strong>Imprimir / salvar em PDF</strong><small>Ficha completa formatada para papel A4.</small></span></button></div>`);
}

function log(message) {
  const c = state.npc.combat;
  c.log.unshift(`R${c.round} · ${message}`);
  c.log = c.log.slice(0, 40);
  markDirty();
}
async function roll(expression, label) {
  const result = await api('roll', {
    expression
  });
  lastRoll = {
    expression,
    label
  };
  $('#dice-panel').hidden = false;
  $('#dice-panel').innerHTML = `<button class="close" data-action="close-dice" aria-label="Fechar dados">×</button><span class="tiny">OS DADOS DECIDEM</span><div class="dice-result">${result.total}</div><small>${esc(result.expression)} · ${esc(result.details.join(' / '))}</small><p class="dice-label">${esc(label||'Rolagem livre')}</p><button class="btn small" data-action="reroll">Rolar novamente ↻</button>`;
  if (state.npc) {
    log(`${label||'Dados'}: ${result.total} (${result.expression}).`);
    if (state.tab === 'combat') renderSheet();
  }
}

function getAmount(key) {
  const input = $(`#amount-${key}`);
  if (!input?.reportValidity()) return null;
  const value = Number(input.value);
  if (!Number.isInteger(value) || value < 0 || value > 100000) throw Error('Informe uma quantidade inteira válida.');
  return value;
}

function resourceChange(key, op) {
  const amount = getAmount(key);
  if (amount === null) return;
  const c = state.npc.combat,
    s = state.npc.stats;
  let real = amount;
  if (op === 'minus' && key === 'tenacity' && amount > 3) throw Error('No modo Mastery, gaste no máximo 3 Tenacity por rolagem.');
  if (op === 'minus' && key !== 'hp' && real > c[key]) throw Error(`Reserva de ${key.toUpperCase()} insuficiente.`);
  if (op === 'minus' && key === 'hp') {
    const absorbed = Math.min(c.tempHp, amount);
    c.tempHp -= absorbed;
    real -= absorbed;
    log(`${amount} de dano recebido; ${absorbed} absorvido por HP temporário. DR deve ser descontado antes de informar o dano.`);
  } else log(`${key.toUpperCase()}: ${op==='minus'?'−':'+'}${amount}.`);
  c[key] = Math.max(0, Math.min(s[key], c[key] + (op === 'minus' ? -real : real)));
  markDirty(true);
}

async function navigate() {
  if($('#sheet-wrap')) rememberSheet($('#sheet-wrap'));
  const page = location.hash.slice(1) || 'creator';
  state.page = ['creator', 'sessions', 'encounters', 'library', 'catalog', 'rules'].includes(page) ? page : 'creator';
  $$('[data-nav]').forEach(a => {
    a.classList.toggle('active', a.dataset.nav === state.page);
    a.setAttribute('aria-current', a.dataset.nav === state.page ? 'page' : 'false');
  });
  $('#breadcrumb').textContent = {
    home: 'Central do mestre', session:'Mesa de combate', groups:'Grupos de jogadores', journal:'Diário de campanha', improv:'Improviso',
    creator: 'Criar NPC',
    sessions: 'Sessões',
    encounters: 'Encontros',
    library: 'Meu arquivo',
    catalog: 'Catálogo de técnicas',
    rules: 'Regras e fontes'
  } [state.page];
  document.title = `${$('#breadcrumb').textContent} — Bingo`;
  if (state.page === 'library') {
    await refreshLibrary();
    renderLibrary();
  } else if(state.page==='sessions') {
    await refreshLibrary();
    await sessions.render();
  } else if(state.page==='encounters') await encounters.render();
  else({
    creator: renderCreator,
    catalog: renderCatalog,
    rules: renderRules
  } [state.page])();
}

const handlers = {
  'undo-model-delete':()=>studio.undoModelDelete(),
  'focus-sheet':()=>{ui.focused=!ui.focused;$('.creator-grid').classList.toggle('sheet-focus',ui.focused);renderSheet();$('#sheet-wrap').scrollIntoView({block:'start'});},
  'expand-sheet':b=>{const items=$$('.action-card',$('#sheet-wrap'));const expand=items.some(x=>!x.open);items.forEach(x=>x.open=expand);b.textContent=expand?'Recolher tudo':'Expandir tudo';},
  'undo-encounter':()=>encounters.undo(),
  'undo-encounter-delete':()=>encounters.undoDelete(),
  'undo-session-delete':()=>sessions.undoDelete(),
  'go-creator': () => {
    location.hash = 'creator';
  },
  'undo-generation': () => {
    if (!previousDraft) return;
    state.npc = previousDraft.npc;
    state.config = previousDraft.config;
    state.dirty = previousDraft.dirty;
    previousDraft = null;
    revision++;
    persist();
    if (state.page === 'creator') renderCreator();
    else location.hash = 'creator';
    toast('Ficha anterior recuperada.');
  },
  lock: b => {
    const key = b.dataset.key;
    if (state.locks.has(key)) state.locks.delete(key);
    else state.locks.add(key);
    b.setAttribute('aria-pressed', state.locks.has(key));
    b.textContent = state.locks.has(key) ? '▣' : '◇';
    persist();
  },
  kind: b => {
    state.config.kind = b.dataset.value;
    persist();
    renderCreator();
  },
  generate: () => generate(),
  randomize: () => generate(true),
  save,
  'apply-config': applyConfig,
  'upgrade-jutsus': async () => {
    const input=clone(state.npc); input.config.jutsuSource='jiraya';
    state.npc=await api('recalculate',input); state.config={...defaults,...state.npc.config};
    markDirty();persist();renderCreator();toast('Kit substituído por jutsus do Jiraya. Salve para guardar a alteração.');
  },
  preset: async b => {
    const p = {
      infiltrator: {
        level: 8,
        class: 'Standard',
        role: 'Lurker',
        clan: 'Uchiha',
        armor: 'Leve'
      },
      guardian: {
        level: 10,
        class: 'Elite',
        role: 'Defender',
        clan: 'Senju',
        armor: 'Pesada'
      },
      healer: {
        level: 8,
        class: 'Standard',
        role: 'Supporter',
        jutsuMedical: true,
        jutsuStyle: 'Ninjutsu',
        clan: 'Uzumaki',
        attitude: 'Aliado',
        armor: 'Leve'
      },
      boss: {
        level: 12,
        class: 'Solo',
        role: 'Controller',
        clan: 'Uchiha',
        attitude: 'Hostil',
        armor: 'Média',
        players: 4
      }
    } [b.dataset.key];
    state.config = {
      ...defaults,
      ...p
    };
    renderCreator();
    await generate();
  },
  tab: b => {
    state.tab = b.dataset.tab;
    renderSheet();
    $(`#tab-${state.tab}`)?.focus({
      preventScroll: true
    });
  },
  'edit-story': editStory,
  'close-modal': closeModal,
  'save-story': () => {
    const form = $('#story-form');
    if (!form.reportValidity()) return;
    const values = Object.fromEntries(new FormData(form));
    values.name = values.name.trim();
    if (!values.name) throw Error('Informe um nome para o NPC.');
    Object.assign(state.npc, values);
    state.npc.config.name = state.npc.name;
    markDirty(true);
    closeModal();
    toast('História atualizada.');
  },
  'edit-attributes': editAttributes,
  'save-attributes': async () => {
    const form = $('#attrs-form');
    if (!form.reportValidity()) return;
    const n = clone(state.npc);
    n.config.attributes = Object.fromEntries([...new FormData(form)].map(([k, v]) => [k, Number(v)]));
    state.npc = await api('recalculate', n);
    state.config.attributes = {
      ...n.config.attributes
    };
    markDirty(true);
    closeModal();
    toast('Atributos recalculados. Reservas restauradas.');
  },
  'reset-attributes': async () => {
    const n = clone(state.npc);
    delete n.config.attributes;
    state.npc = await api('recalculate', n);
    delete state.config.attributes;
    markDirty(true);
    closeModal();
  },
  'manual-action': manualAction,
  'save-action': async () => {
    const form = $('#action-form');
    if (!form.reportValidity()) return;
    const values = Object.fromEntries(new FormData(form));
    if (values.damage) await api('roll', {
      expression: values.damage
    });
    state.npc.actions.push({
      id: crypto.randomUUID(),
      ...values,
      cost: Number(values.cost),
      attack: values.attack === '' ? null : Number(values.attack),
      damage: values.damage || null,
      type: 'Personalizada',
      review: 'manual',
      source: 'Criação manual da mesa'
    });
    markDirty(true);
    closeModal();
  },
  'remove-action': b => {
    state.npc.actions.splice(Number(b.dataset.index), 1);
    markDirty(true);
  },
  'remove-trait': b => {
    state.npc.traits.splice(Number(b.dataset.index), 1);
    markDirty(true);
  },
  'copy-seed': async () => {
    try {
      await navigator.clipboard.writeText(state.npc.seed);
      toast('Semente copiada.');
    } catch {
      toast(`Semente: ${state.npc.seed}`);
    }
  },
  'minion-save': () => toast('Lacaios falham automaticamente nos testes de resistência neste perfil.'),
  roll: b => roll(b.dataset.expression, b.dataset.label),
  reroll: () => lastRoll && roll(lastRoll.expression, lastRoll.label),
  'close-dice': () => {
    $('#dice-panel').hidden = true;
  },
  'custom-roll': () => openModal('Que os dados decidam.', 'Até 100 dados por rolagem.', `<label for="custom-dice">Expressão</label><input id="custom-dice" placeholder="1d20+6" value="1d20+6" maxlength="60">`, `<button class="btn primary" data-action="do-custom-roll">Rolar dados</button>`),
  'do-custom-roll': async () => {
    await roll($('#custom-dice').value, 'Rolagem livre');
    closeModal();
  },
  'spend-cp': b => {
    const a = state.npc.actions[Number(b.dataset.index)],
      c = state.npc.combat;
    if (c.cp < a.cost) throw Error('Chakra insuficiente para esta técnica.');
    c.cp -= a.cost;
    log(`${a.name}: gastou ${a.cost} CP. Resolva o efeito na mesa.`);
    renderSheet();
    toast(`${a.cost} CP gastos · ${c.cp} restantes.`);
  },
  resource: b => resourceChange(b.dataset.key, b.dataset.op),
  'temp-hp': () => {
    const value = getAmount('tempHp');
    if (value === null) return;
    state.npc.combat.tempHp = value;
    log(`HP temporário definido em ${value}.`);
    renderSheet();
  },
  'next-turn': () => {
    const c = state.npc.combat;
    if (c.round >= 9999) return;
    c.round++;
    c.tenacity = Math.min(state.npc.stats.tenacity, c.tenacity + 2);
    log('Início do turno próprio. Recuperação de Tenacity aplicada. Renove a reação e confira a duração dos efeitos.');
    renderSheet();
  },
  'reset-combat': () => openModal('Restaurar o encontro?', 'Os dados da ficha e a história serão preservados.', '<p>Vida, chakra e Tenacity voltam ao máximo. Rodada, fases, condições e registro voltam ao estado inicial.</p>', `<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-action="confirm-reset">Restaurar combate</button>`),
  'confirm-reset': () => {
    const s = state.npc.stats;
    state.npc.combat = {
      hp: s.hp,
      cp: s.cp,
      tenacity: s.tenacity,
      tempHp: 0,
      round: 1,
      phase: 1,
      conditions: [],
      log: []
    };
    markDirty(true);
    closeModal();
  },
  gate: () => {
    const c = state.npc.combat,
      s = state.npc.stats;
    if (c.phase >= 3 || c.hp <= 0 || c.hp > s.gates[c.phase - 1]) return;
    c.phase++;
    c.tenacity = s.tenacity;
    if (c.cp === 0) c.cp = Math.floor(s.cp * .3);
    log(`Gate atravessado: fase ${c.phase}. Resolva limpeza de efeitos e cura condicional manualmente. HP não é restaurado automaticamente.`);
    renderSheet();
  },
  'add-condition': () => {
    const value = $('#condition').value;
    if (!state.npc.combat.conditions.includes(value)) {
      state.npc.combat.conditions.push(value);
      log(`Condição adicionada: ${value}.`);
      renderSheet();
    }
  },
  'remove-condition': b => {
    const removed = state.npc.combat.conditions.splice(Number(b.dataset.index), 1);
    log(`Condição removida: ${removed[0]}.`);
    renderSheet();
  },
  favorites: () => {
    state.favorites = !state.favorites;
    renderLibrary();
  },
  favorite: async b => {
    const n = clone(state.saved.find(n => n.id === b.dataset.id));
    n.favorite = !n.favorite;
    await api('npcs', n);
    if (state.npc?.id === n.id) {
      state.npc.favorite = n.favorite;
      persist();
    }
    await refreshLibrary();
    renderLibrary();
  },
  'open-npc': b => {
    state.npc = clone(state.saved.find(n => n.id === b.dataset.id));
    state.config = {
      ...state.npc.config
    };
    if (state.config.role === 'Solo') state.config.role = 'Controller';
    state.dirty = false;
    state.tab = 'sheet';
    persist();
    location.hash = 'creator';
  },
  duplicate: async b => {
    const n = clone(state.saved.find(n => n.id === b.dataset.id));
    delete n.id;
    delete n.createdAt;
    delete n.updatedAt;
    n.name = (n.name + ' · cópia').slice(0, 90);
    await api('npcs', n);
    await refreshLibrary();
    renderLibrary();
    toast('Uma cópia foi salva no arquivo.');
  },
  delete: async b => {
    deletedNpc = clone(state.saved.find(n => n.id === b.dataset.id));
    await api(`npcs/${b.dataset.id}`, undefined, 'DELETE');
    if (state.npc?.id === b.dataset.id) {
      delete state.npc.id;
      state.dirty = true;
      persist();
    }
    await refreshLibrary();
    renderLibrary();
    toast('NPC removido do arquivo.', false, {
      key: 'undo-delete',
      label: 'Desfazer'
    });
  },
  'undo-delete': async () => {
    if (!deletedNpc) return;
    await api('npcs', deletedNpc);
    deletedNpc = null;
    await refreshLibrary();
    if (state.page === 'library') renderLibrary();
    toast('NPC restaurado.');
  },
  'catalog-kind': b => {
    state.catalogue = {
      kind: b.dataset.kind,
      q: '',
      rank: '',
      group: '',
      page: 1
    };
    renderCatalog();
  },
  'catalog-page': async b => {
    state.catalogue.page += Number(b.dataset.delta);
    await loadCatalog();
    $('#catalog-results').scrollIntoView({
      behavior: 'smooth',
      block: 'start'
    });
  },
  'catalog-detail': b => catalogDetail(Number(b.dataset.index)),
  'catalog-add': b => catalogAdd(Number(b.dataset.index)),
  export: exportModal,
  'export-json': () => {
    download(JSON.stringify(state.npc, null, 2), filename() + '.json');
    closeModal();
  },
  'export-md': () => {
    download(markdown(state.npc), filename() + '.md', 'text/markdown;charset=utf-8');
    closeModal();
  },
  print: () => {
    closeModal();
    state.tab = 'sheet';
    renderSheet();
    $$('.action-card, .jutsu-original').forEach(el => el.open = true);
    window.print();
  },
  backup: async () => {
    const backup = await api('backup');
    if (!backup.npcs.length && !backup.encounters?.length && !backup.models?.length && !backup.sessions?.length) {
      toast('Salve um NPC ou encontro antes de criar um backup.');
      return;
    }
    download(JSON.stringify(backup, null, 2), `bingo-backup-${new Date().toISOString().slice(0,10)}.json`);
  },
  import: () => $('#import-file').click(),
  'reset-library': () => { state.libraryQuery=''; state.libraryClass=''; state.favorites=false; Object.assign(studio.filters,{role:'',attitude:'',campaign:''}); renderLibrary(); },
  retry: () => location.reload(),
};
document.addEventListener('click', async event => {
  const b = event.target.closest('[data-action]');
  if (!b || b.disabled) return;
  const fn = handlers[b.dataset.action];
  if (!fn) return;
  try {
    await fn(b);
  } catch (e) {
    toast(e.message, true);
  }
});
document.addEventListener('click', event => {
  if (event.target.closest('[data-open-traits]')) state.catalogue = {
    kind: 'trait',
    q: '',
    rank: '',
    group: '',
    page: 1
  };
});
document.addEventListener('change', event => {
  const t = event.target;
  try {
    if (t.dataset.config) {
      const k = t.dataset.config;
      state.config[k] = t.type === 'checkbox' ? t.checked : ['level', 'players', 'complexity', 'jutsuCount'].includes(k) ? Number(t.value) : t.value;
      if (k === 'class') {
        $('#cfg-role').disabled = t.value === 'Solo';
      }
      persist();
    }
    if (t.id === 'library-class') {
      state.libraryClass = t.value;
      renderLibrary();
    }
    if (t.id === 'catalog-rank' || t.id === 'catalog-group') {
      state.catalogue[t.id === 'catalog-rank' ? 'rank' : 'group'] = t.value;
      state.catalogue.page = 1;
      loadCatalog().catch(e => toast(e.message, true));
    }
  } catch (e) {
    toast(e.message, true);
  }
});
document.addEventListener('input', event => {
  const t = event.target;
  if(t.id==='cfg-seed')ui.seed=t.value;
  if (t.id === 'npc-notes') {
    state.npc.notes = t.value;
    markDirty();
  }
  if (t.id === 'catalog-search') {
    state.catalogue.q = t.value;
    state.catalogue.page = 1;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => loadCatalog().catch(e => toast(e.message, true)), 200);
  }
  if (t.id === 'library-search') {
    state.libraryQuery = t.value;
    const start = t.selectionStart;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
      renderLibrary();
      $('#library-search').focus();
      $('#library-search').setSelectionRange(start, start);
    }, 180);
  }
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') $('#dice-panel').hidden = true;
  if (event.target.matches('[role=tab]') && ['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) {
    event.preventDefault();
    const keys = ['sheet', 'story', 'combat', 'calculations'];
    let index = keys.indexOf(state.tab);
    index = event.key === 'Home' ? 0 : event.key === 'End' ? 3 : (index + (event.key === 'ArrowRight' ? 1 : 3)) % 4;
    state.tab = keys[index];
    renderSheet();
    $(`#tab-${state.tab}`).focus();
  }
    if ((event.ctrlKey || event.metaKey) && event.key === 's' && ['creator','encounters'].includes(state.page)) {
      event.preventDefault();
      (state.page==='encounters'?encounters.save():save()).catch(e => toast(e.message, true));
  }
});
$('#import-file').addEventListener('change', async event => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    if (file.size > 12_000_000) throw Error('O backup precisa ter até 12 MB.');
    let data;
    try {
      data = JSON.parse(await file.text());
    } catch {
      throw Error('Este arquivo não contém JSON válido.');
    }
    const result = await api('import', data);
    await refreshLibrary();
    if (state.page === 'library') renderLibrary();
    if(state.page==='encounters'){await encounters.loadSaved();if(encounters.view==='archive')encounters.renderArchive();}
    if(state.page==='sessions')await sessions.render();
    toast(`${result.count} ficha(s)${result.encounters?`, ${result.encounters} encontro(s)`:''}${result.models?`, ${result.models} modelo(s)`:''}${result.sessions?`, ${result.sessions} sessão(ões)`:''} importados como cópias.`);
  } catch (e) {
    toast(e.message, true);
  } finally {
    event.target.value = '';
  }
});
window.addEventListener('hashchange', () => navigate().catch(e => toast(e.message, true)));
window.addEventListener('pagehide', persist);
async function boot() {
  try {
    state.meta = await api('meta');
    await refreshLibrary();
    try {
      const draft = JSON.parse(localStorage.getItem('bingo.draft.v1') || 'null');
      if (draft?.npc?.schemaVersion === 1 && draft.npc.profile === 'mesa-1.0') {
        state.npc = draft.npc;
        state.config = {
          ...defaults,
          ...draft.config
        };
        state.locks = new Set(draft.locks || ['level', 'class']);
        state.dirty = draft.dirty ?? true;
      }
    } catch {
      localStorage.removeItem('bingo.draft.v1');
    }
    if (!state.npc) {
      state.npc = await api('generate', {
        config: state.config
      });
      persist();
    }
    state.npc=await localizeJutsus(state.npc,api);
    persist();
    await navigate();
  } catch (e) {
    $('#main').innerHTML = `<div class="empty"><h1>Vamos reabrir o estúdio.</h1><p>${esc(e.message)}</p><button class="btn primary" data-action="retry">Tentar novamente</button></div>`;
  }
}
const ui = {advanced:false,jutsus:false, focused:false, seed:'', sheets:new Map()};
function updateDisclosureToggle(){
  const root=$('#sheet-wrap');if(!root)return;
  const button=$('[data-action=expand-sheet]',root),cards=$$('.action-card',root);
  if(button)button.textContent=cards.length&&cards.every(x=>x.open)?'Recolher tudo':'Expandir tudo';
}
document.addEventListener('toggle',event=>{
  if(event.target.matches('.action-card'))updateDisclosureToggle();
  if(event.target.matches('.config-panel>.advanced'))ui.advanced=event.target.open;
},true);
function rememberSheet(root) {
  const oldKey=root.dataset.sheetKey;
  const newKey=state.npc?.seed||'';
  const tab=root.dataset.sheetTab;
  const snapshots=ui.sheets.get(oldKey)||{};
  if(oldKey&&tab) snapshots[tab]={
    details:$$('details',root).map(el=>({key:el.dataset.disclosure,open:el.open})),
    amounts:Object.fromEntries($$('input[id^="amount-"]',root).map(el=>[el.id,el.value]))
  };
  if(oldKey)ui.sheets.set(oldKey,snapshots);
  const active=document.activeElement;
  const focus=oldKey===newKey&&root.contains(active)&&active?.dataset.action ? {action:active.dataset.action,index:active.dataset.index,key:active.dataset.key,op:active.dataset.op} : null;
  const snapshot=ui.sheets.get(newKey)?.[state.tab];
  return ()=>{
    root.dataset.sheetKey=newKey;root.dataset.sheetTab=state.tab;
    $$('details',root).forEach((el,i)=>{
      el.dataset.disclosure=el.querySelector('h4')?.textContent?.trim()||`detail-${i}`;
      const previous=snapshot?.details.find(x=>x.key===el.dataset.disclosure);
      if(previous)el.open=previous.open;
    });
    Object.entries(snapshot?.amounts||{}).forEach(([id,value])=>{const el=$(`#${CSS.escape(id)}`,root);if(el)el.value=value;});
    updateDisclosureToggle();
    if(focus){const button=$$('[data-action]',root).find(b=>Object.entries(focus).every(([k,v])=>b.dataset[k]===v));button?.focus({preventScroll:true});}
    if(ui.sheets.size>30)ui.sheets.delete(ui.sheets.keys().next().value);
  };
}
const encounters=new EncounterStudio({api,toast,esc,fold,sign,attrShort,factionNames,heading,download,filename,markdown,openModal,closeModal,refreshLibrary,
  decorate:()=>studio.decorateEncounters(),decorateResult:()=>studio.decorateEncounterResult(),
  meta:()=>state.meta, importFile:()=>$('#import-file').click(),
  openNpc:npc=>{
    previousDraft={npc:state.npc,config:clone(state.config),dirty:state.dirty};
    delete npc.id;state.npc=npc;state.config=clone(npc.config);if(state.config.role==='Solo')state.config.role='Controller';state.tab='sheet';markDirty();persist();location.hash='creator';
    toast('Cópia aberta no criador. O encontro mantém sua própria ficha.',false,{key:'undo-generation',label:'Voltar ao NPC anterior'});
  }
});
const sessions=new SessionStudio({api,toast,esc,fold,heading,download,openModal,closeModal,
  saved:()=>state.saved, openSaved:id=>handlers['open-npc']({dataset:{id}})
});
const studio=new CreationStudio({api,toast,esc,fold,sign,attrShort,openModal,closeModal,download,filename,refreshLibrary,
  npc:()=>state.npc,config:()=>state.config,locks:()=>[...state.locks],meta:()=>state.meta,tab:()=>state.tab,
  saved:()=>state.saved,encounters:()=>encounters,renderLibrary,
  setNpc:npc=>{state.npc=npc;state.config=clone(npc.config);if(state.config.role==='Solo')state.config.role='Controller';markDirty();persist();if(state.page==='creator')renderCreator();else location.hash='creator';},
  setConfig:(config,locks)=>{state.config={...defaults,...config};state.locks=new Set(locks);persist();if(state.page==='creator')renderCreator();else location.hash='creator';},
  openSaved:id=>handlers['open-npc']({dataset:{id}})
});
boot();
