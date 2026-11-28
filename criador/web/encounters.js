import { jutsuDefaults, jutsuOptions, sourceLink, sourceBadge, selectionNotice, summaryHtml, descriptionHtml, localizeJutsus } from './jutsus.js';
const $ = (s,root=document)=>root.querySelector(s);
const $$ = (s,root=document)=>[...root.querySelectorAll(s)];
const copy = x=>structuredClone(x);
const number = n=>Number(n).toLocaleString('pt-BR',{maximumFractionDigits:2});
const classes={Minion:'Lacaio',Standard:'Padrão',Elite:'Elite',Solo:'Chefe solo'};

export class EncounterStudio {
  constructor(app) {
    this.app=app;
    this.config={...jutsuDefaults,party:Array.from({length:4},(_,i)=>({name:`Jogador ${i+1}`,level:8})),difficulty:'moderate',composition:'mixed',enemyCount:0,terrain:'forest',objective:'recover',faction:'Leaf Shinobi',clan:'Aleatório',element:'Auto',complexity:2,name:''};
    this.encounter=null;this.saved=[];this.busy=false;this.dirty=false;this.pending=false;this.seed='';this.view='build';this.query='';this.deleted=null;
    try {
      const draft=JSON.parse(localStorage.getItem('bingo.encounters.v1'));
      if(draft?.config?.party?.length){this.config={...this.config,...draft.config};this.encounter=draft.encounter;this.dirty=draft.dirty;this.pending=draft.pending||false;}
    } catch { /* Ignore an unreadable draft; saved encounters are still in SQLite. */ }
    document.addEventListener('click',event=>{
      const button=event.target.closest('[data-enc]');
      if(button&&!button.disabled)this.click(button).catch(error=>this.app.toast(error.message,true));
    });
    document.addEventListener('change',event=>this.change(event.target));
    document.addEventListener('input',event=>{
      const el=event.target;
      if(el.id==='enc-notes'&&this.encounter){this.encounter.notes=el.value;this.dirty=true;this.persist();this.status();}
      if(el.id==='enc-seed')this.seed=el.value;
      if(el.id==='enc-search'){this.query=el.value;this.renderArchiveCards();}
    });
  }
  get esc(){return this.app.esc;}
  get meta(){return this.app.meta().encounters;}
  persist(){try{localStorage.setItem('bingo.encounters.v1',JSON.stringify({config:this.config,encounter:this.encounter,dirty:this.dirty,pending:this.pending}));}catch{this.app.toast('O rascunho excedeu o espaço do navegador. Salve o encontro no arquivo local.',true);}}
  status(){const el=$('#enc-status');if(el)el.textContent=this.dirty?'Rascunho · salve para guardar no arquivo':'Salvo no arquivo local';}
  opt(values,current){return Object.entries(values).map(([value,label])=>`<option value="${this.esc(value)}" ${String(current)===value?'selected':''}>${this.esc(label)}</option>`).join('');}
  select(key,label,values){return `<div class="field"><label for="enc-${key}">${label}</label><select id="enc-${key}" data-enc-config="${key}">${this.opt(values,this.config[key])}</select></div>`;}
  async render(){
    if(this.encounter){this.encounter=await localizeJutsus(this.encounter,this.app.api);this.persist();}
    $('#main').innerHTML=this.app.heading('',this.view==='archive'?'Encontros salvos':'Criar encontro','',`<div class="toolbar-actions"><button class="btn" data-enc="archive">${this.view==='archive'?'Voltar ao criador':'Encontros salvos'}</button></div>`)+`<div id="enc-workspace"></div>`;
    if(this.view==='archive'){await this.loadSaved();this.renderArchive();}else this.renderBuilder();
  }
  renderBuilder(){
    const jutsuOpen=$('.encounter-config .jutsu-options')?.open||false;
    const c=this.config,meta=this.app.meta();
    $('#enc-workspace').innerHTML=`<div class="encounter-grid"><form id="enc-form" class="panel encounter-config" novalidate>
      <div class="section-title"><h2>Grupo de jogadores</h2></div>
      <p class="section-sub">O orçamento considera o nível de cada personagem.</p>
      <div class="form-grid"><div class="field"><label for="enc-players">Jogadores</label><input id="enc-players" type="number" min="1" max="10" value="${c.party.length}" required></div><div class="field"><label for="enc-level">Nível para todos</label><div class="input-button"><input id="enc-level" type="number" min="1" max="30" value="${c.party[0].level}" required><button type="button" class="btn small" data-enc="uniform-level" title="Aplicar nível a todos">Aplicar</button></div></div></div>
      <details class="disclosure party-details" data-enc-disclosure="party"><summary><span>Níveis individuais</span><span class="summary-hint">${c.party.length} jogadores</span></summary><div class="disclosure-body"><div id="party-fields">${this.partyFields()}</div></div></details>
      <div class="section-heading"><h3>Dificuldade</h3></div>
      <div class="difficulty-options" role="group" aria-label="Dificuldade desejada">${Object.entries(this.meta.difficulties).map(([k,l],i)=>`<button type="button" data-enc="difficulty" data-value="${k}" aria-pressed="${c.difficulty===k}" class="difficulty-option ${c.difficulty===k?'selected':''}"><span class="difficulty-dots">${'●'.repeat(i+1)}</span>${l}</button>`).join('')}</div>
      <div class="form-grid">${this.select('composition','Composição',this.meta.compositions)}<div class="field"><label for="enc-enemyCount">Quantidade de inimigos</label><select id="enc-enemyCount" data-enc-config="enemyCount">${this.opt(Object.fromEntries([[0,'Automática'],...Array.from({length:24},(_,i)=>[i+1,String(i+1)])]),c.enemyCount)}</select></div></div>
      <details class="disclosure" data-enc-disclosure="scene"><summary><span>Cenário e identidade</span><span class="summary-hint">Personalizar</span></summary><div class="disclosure-body"><div class="form-grid">
        ${this.select('objective','Objetivo',this.meta.objectives)}${this.select('terrain','Terreno',this.meta.terrains)}
        ${this.select('faction','Afiliação',Object.fromEntries(['Aleatória',...meta.factions].map(x=>[x,this.app.factionNames[x]||x])))}
        ${this.select('clan','Clã / tipo',Object.fromEntries(['Aleatório',...meta.clans].map(x=>[x,x])))}
        ${this.select('element','Natureza',Object.fromEntries(['Auto',...meta.elements].map(x=>[x,x==='Auto'?'Automática':x])))}
        ${this.select('complexity','Recursos dos NPCs',{1:'Essencial',2:'Equilibrados',3:'Detalhados'})}
        <div class="field full"><label for="enc-name">Nome do encontro (opcional)</label><input id="enc-name" data-enc-config="name" maxlength="90" value="${this.esc(c.name)}" placeholder="Uma nova missão…"></div>
        <div class="field full"><label for="enc-seed">Semente (opcional)</label><input id="enc-seed" maxlength="100" value="${this.esc(this.seed)}" placeholder="Deixe vazio para um novo sorteio"></div>
      </div></div></details>
      ${jutsuOptions(c,true)}
      <div class="config-cta"><button type="button" class="btn primary wide" data-enc="generate">Gerar encontro</button><p class="helper">Cada adversário recebe uma ficha completa. A composição pode ser ajustada depois.</p></div>
      <a class="source-link compact" href="/docs/encontros" target="_blank" rel="noopener">Como a dificuldade é calculada ↗</a>
    </form><section id="enc-result" class="encounter-result" aria-label="Encontro gerado"></section></div>`;
    $('.encounter-config .jutsu-options').open=jutsuOpen;
    this.renderResult();
    this.app.decorate?.();
  }
  partyFields(){return this.config.party.map((p,i)=>`<div class="party-row"><span class="party-number">${String(i+1).padStart(2,'0')}</span><input aria-label="Nome do jogador ${i+1}" data-party-name="${i}" value="${this.esc(p.name)}" maxlength="60"><label><span>Nível</span><input aria-label="Nível do jogador ${i+1}" data-party-level="${i}" type="number" min="1" max="30" value="${p.level}" required></label></div>`).join('');}
  pendingChange(){this.pending=!!this.encounter;this.persist();const banner=$('#enc-pending');if(banner)banner.hidden=!this.pending;}
  change(el){
    if(!$('#enc-form'))return;
    if(el.dataset.npcClass!==undefined){
      const level=$(`[data-npc-level="${el.dataset.npcClass}"]`);
      level.min=el.value==='Solo'?5:el.value==='Elite'?3:1;
      return;
    }
    if(el.id==='enc-players'){
      if(!el.reportValidity())return;
      const count=Number(el.value);this.config.party=Array.from({length:count},(_,i)=>this.config.party[i]||{name:`Jogador ${i+1}`,level:Number($('#enc-level').value)||8});
      $('#party-fields').innerHTML=this.partyFields();$('.party-details .summary-hint').textContent=`${count} jogadores`;this.pendingChange();
    } else if(el.dataset.encConfig){
      this.config[el.dataset.encConfig]=el.type==='checkbox'?el.checked:['enemyCount','complexity','jutsuCount'].includes(el.dataset.encConfig)?Number(el.value):el.value;this.pendingChange();
    } else if(el.dataset.partyLevel!==undefined){if(el.reportValidity()){this.config.party[Number(el.dataset.partyLevel)].level=Number(el.value);this.pendingChange();}}
    else if(el.dataset.partyName!==undefined){this.config.party[Number(el.dataset.partyName)].name=el.value;this.pendingChange();}
  }
  renderResult(){
    const root=$('#enc-result');if(!root)return;
    const opened=new Set($$('details[open]',root).map(x=>x.dataset.encDisclosure));
    if(!this.encounter){root.innerHTML=`<div class="encounter-empty panel"><h2>Nenhum encontro aberto</h2><p>Defina os jogadores e a dificuldade para gerar uma composição.</p></div>`;return;}

    const n=this.encounter,a=n.analysis,esc=this.esc;
    root.innerHTML=`<div id="enc-pending" class="notice warn" ${this.pending?'':'hidden'}>Você alterou as opções. Clique em <strong>Gerar encontro</strong> para aplicá-las. O resultado abaixo ainda representa a configuração anterior.</div>
      ${n.npcs.some(x=>!x.config.jutsuSource||x.config.jutsuSource==='freeform')?`<div class="notice warn jutsu-notice"><strong>Há NPCs com técnicas freeform neste encontro.</strong><p>Substitua os kits automáticos por jutsus do livro. A história e os recursos manuais são preservados; as reservas são restauradas.</p><button class="btn small" data-enc="upgrade-jutsus">Usar Jiraya nos adversários</button></div>`:''}
      <div class="sheet-toolbar"><span id="enc-status" class="draft-status"></span><div class="toolbar-actions"><button class="btn" data-enc="export">Exportar</button><button class="btn primary" data-enc="save">${n.id?'Salvar alterações':'Salvar encontro'}</button></div></div>
      <article class="encounter-overview panel"><header class="encounter-hero"><div class="sheet-kicker">${a.players} jogadores</div><h2>${esc(n.name)}</h2><div class="chip-row"><span class="difficulty-badge ${a.difficulty}">${esc(a.label)}</span><span class="chip">${a.enemyCount} adversário${a.enemyCount>1?'s':''}</span><span class="chip">${esc(this.meta.compositions[n.config.composition])}</span></div></header>
      <div class="budget-strip"><div><span>NÍVEL MÉDIO · PAL</span><strong>${number(a.pal)}</strong></div><div><span>NÍVEL RELATIVO · REL</span><strong>${number(a.rel)}</strong></div><div><span>DIFERENÇA</span><strong>${a.delta>=0?'+':''}${number(a.delta)}</strong></div></div>
      <div class="encounter-context"><div><h3>Objetivo da missão</h3><p>${esc(n.objective)}</p></div><div><h3>Terreno</h3><p>${esc(n.terrain)}</p></div><details class="disclosure" data-enc-disclosure="twist"><summary>Complicação</summary><div class="disclosure-body"><p>${esc(n.twist)}</p></div></details></div>
      </article>
      ${a.warnings.map(w=>`<div class="notice warn encounter-warning">${esc(w)}</div>`).join('')}
      <div class="section-heading roster-heading"><div><h3>Adversários do encontro</h3></div><button class="btn small" data-enc="add" ${n.npcs.length>=24?'disabled':''}>+ Adversário</button></div>
      <div class="encounter-roster">${n.npcs.map((npc,i)=>this.npcCard(npc,i)).join('')}</div>
      <details class="disclosure budget-details panel" data-enc-disclosure="budget"><summary><span>Entenda o orçamento</span><span class="summary-hint">TEL ${number(a.tel)} → REL ${number(a.rel)}</span></summary><div class="disclosure-body">
        <div class="table-scroll"><table class="rules-table"><thead><tr><th>Adversário</th><th>Nível + mod</th><th>Peso</th><th>Ajuste</th><th>Contribuição</th></tr></thead><tbody>${a.rows.map(r=>`<tr><td>${esc(r.name)}</td><td>${r.budgetLevel}</td><td>×${number(r.weight)}</td><td>×${number(r.levelFactor)}</td><td>${number(r.adjusted)}</td></tr>`).join('')}</tbody></table></div>
        <p class="notice">REL = ${number(a.adjustedTel)} × ${number(a.quantityMultiplier)} ÷ ${a.players} = <strong>${number(a.rel)}</strong>. Diferença exata: ${number(a.delta)}; diferença arredondada para classificação: ${a.roundedDelta}.</p><p class="helper">O multiplicador de quantidade cresce 0,5 a cada dois inimigos além do número de jogadores. A classificação arredonda a diferença ao inteiro mais próximo; empate se afasta de zero.</p><a class="source-link compact" href="/source/kage#page=19" target="_blank" rel="noopener">Kage Guide · PDF 19 ↗</a>
      </div></details>
      <div class="panel encounter-notes"><label for="enc-notes">Notas para a sessão</label><textarea id="enc-notes" maxlength="12000" placeholder="Posições iniciais, informações, alianças, recompensas…">${esc(n.notes)}</textarea><div class="encounter-bottom"><span class="helper">Semente <code>${esc(n.seed)}</code></span><button class="btn small" data-enc="save-npcs">Copiar NPCs para Meu arquivo</button></div><p class="helper">A dificuldade é uma estimativa de orçamento. Terreno, recursos dos jogadores e sinergias exigem avaliação da mesa.</p></div>`;
    $$('details',root).forEach(x=>{if(opened.has(x.dataset.encDisclosure))x.open=true;});this.status();this.app.decorateResult?.();
  }
  npcCard(n,i){const esc=this.esc,c=n.config,s=n.stats;return `<details class="enc-npc panel" data-enc-disclosure="npc-${i}"><summary><span class="roster-number">${String(i+1).padStart(2,'0')}</span><span class="roster-identity"><strong>${esc(n.name)}</strong><small>${esc(this.app.meta().labels[c.role]||c.role)} · ${esc(c.clan)}</small></span><span class="roster-badges"><span class="chip">${classes[c.class]}</span><span class="chip">Nv. ${c.level} · ${c.rank}</span></span></summary><div class="enc-npc-body">
    <div class="mini-stats"><span><strong>${s.hp}</strong> HP</span><span><strong>${s.cp}</strong> CP</span><span><strong>${s.ac}</strong> AC</span><span><strong>${s.dr}</strong> DR</span>${s.tenacity?`<span><strong>${s.tenacity}</strong> Tenacity</span>`:''}</div>
    <p class="roster-tactics">${esc(n.tactics)}</p>
    <div class="roster-edit"><label>Nível<input data-npc-level="${i}" type="number" min="${c.class==='Solo'?5:c.class==='Elite'?3:1}" max="30" value="${c.level}" required></label><label>Classe<select data-npc-class="${i}">${this.opt(classes,c.class)}</select></label><label>Class Mod <span class="muted">(orçamento)</span><select data-npc-mod="${i}">${this.opt({0:'Sem mod',1:'Tier 1 · +2 níveis',2:'Tier 2 · +4 níveis',3:'Tier 3 · +6 níveis'},n.encounterModTier||0)}</select></label><button class="btn small" data-enc="update" data-index="${i}">Aplicar</button></div>
    <div class="roster-actions"><button class="btn small dark" data-enc="preview" data-index="${i}">Consultar ficha</button><button class="btn small" data-enc="reroll" data-index="${i}">Sortear identidade ↻</button><button class="btn small ghost danger" data-enc="remove" data-index="${i}" ${this.encounter.npcs.length<=1?'disabled':''}>Remover</button></div>
    <p class="helper">Ajustar ou sortear este NPC restaura as reservas dele. Class Mod altera apenas o orçamento; seus poderes são manuais.</p>
    </div></details>`;}
  async loadSaved(){this.saved=(await this.app.api('encounters')).encounters;}
  renderArchive(){
    $('#enc-workspace').innerHTML=`<div class="filter-bar"><label class="search-field"><input id="enc-search" aria-label="Buscar encontros" placeholder="Buscar por nome, campanha, tags ou notas…" value="${this.esc(this.query)}"></label><button class="btn primary" data-enc="new">+ Novo encontro</button></div><div id="enc-archive-cards"></div>`;this.renderArchiveCards();
  }
  renderArchiveCards(){const root=$('#enc-archive-cards');if(!root)return;const items=this.saved.filter(n=>this.app.fold([n.name,n.notes,n.tags,n.campaign].join(' ')).includes(this.app.fold(this.query)));root.innerHTML=items.length?`<div class="library-grid encounter-list">${items.map(n=>`<article class="npc-card"><div class="npc-card-top"><span class="tiny">${n.analysis.players} JOGADORES · PAL ${number(n.analysis.pal)}</span><h2>${this.esc(n.name)}</h2><span class="difficulty-badge ${n.analysis.difficulty}">${this.esc(n.analysis.label)}</span></div><div class="npc-card-body"><p>${n.npcs.length} adversário(s) · REL ${number(n.analysis.rel)}</p><div class="card-actions"><button class="btn small dark" data-enc="open" data-id="${n.id}">Abrir encontro</button><button class="btn small ghost" data-enc="delete" data-id="${n.id}">Excluir</button></div></div></article>`).join('')}</div>`:`<div class="empty"><div class="empty-symbol">◈</div><h2>${this.saved.length?'Nenhum encontro encontrado.':'Nenhum encontro salvo'}</h2><p>Salve uma composição para ter todos os NPCs e suas anotações juntos.</p><button class="btn primary" data-enc="new">Criar encontro</button></div>`;}
  async save(){if(!this.encounter)return;this.encounter=await this.app.api('encounters',this.encounter);this.dirty=false;this.persist();this.renderResult();this.app.toast('Encontro salvo com todas as fichas.');}
  preview(index){const n=this.encounter.npcs[index],s=n.stats;this.app.openModal(n.name,`${classes[n.config.class]} · Nível ${n.config.level} · Rank ${n.config.rank}`,`<div class="mini-stats"><span><strong>${s.hp}</strong> HP</span><span><strong>${s.cp}</strong> CP</span><span><strong>${s.ac}</strong> AC</span><span><strong>${s.dr}</strong> DR</span></div><div class="attribute-grid">${Object.entries(s.attributes).map(([k,v])=>`<div class="attribute"><span class="abbr">${this.app.attrShort[k]}</span><strong class="mod">${this.app.sign(v)}</strong></div>`).join('')}</div>${selectionNotice(n,true)}<div class="section-heading"><h3>Ações & técnicas</h3></div>${n.actions.map(a=>`<details class="disclosure"><summary>${this.esc(a.name)} · ${this.esc(a.rank||'Strike')} ${sourceBadge(a)}</summary><div class="disclosure-body"><p class="helper">${this.esc(a.activation)} · ${a.cost!=null?`${a.cost} CP`:this.esc(a.baseCost||'Consulte o custo')} ${summaryHtml(a)} ${a.attack!=null?`· Ataque ${this.app.sign(a.attack)}`:''}${a.dc?`· CD ${a.dc}`:''}</p>${descriptionHtml(a)}<p class="source">Alcance: ${this.esc(a.range)} · ${sourceLink(a)}</p></div></details>`).join('')}<div class="section-heading"><h3>Traços</h3></div>${n.traits.map(t=>`<details class="disclosure"><summary>${this.esc(t.name)}</summary><div class="disclosure-body"><p>${this.esc(t.description)}</p></div></details>`).join('')}<div class="section-heading"><h3>Objetivo pessoal</h3></div><p>${this.esc(n.goal)}</p>`,`<button class="btn" data-action="close-modal">Fechar</button><button class="btn primary" data-enc="edit-npc" data-index="${index}">Abrir cópia no criador</button>`);}
  markdown(){const n=this.encounter,a=n.analysis;return `# ${n.name}\n\nCampanha: ${n.campaign||'—'} · Tags: ${n.tags||'—'}\n\n${a.players} jogadores · PAL ${number(a.pal)} · **${a.label}** · REL ${number(a.rel)}\n\nDificuldade pedida: ${this.meta.difficulties[n.config.difficulty]}. ${a.matched?'Atingida.':'Não atingida nesta composição.'}\n\n## Jogadores\n\n${n.config.party.map(p=>`- ${p.name}: nível ${p.level}`).join('\n')}\n\n## Cena\n\n${n.objective}\n\n${n.terrain}\n\nComplicação: ${n.twist}\n\n## Orçamento\n\nTEL ${number(a.tel)}; após ajuste de nível ${number(a.adjustedTel)}; quantidade ×${number(a.quantityMultiplier)}; dividido por ${a.players} jogadores. Diferença ${number(a.delta)}, arredondada ${a.roundedDelta}.\n\n${a.rows.map(r=>`- ${r.name}: nível orçado ${r.budgetLevel} × classe ${r.weight} × ajuste ${r.levelFactor} = ${r.adjusted}.`).join('\n')}\n\n${a.warnings.join('\n\n')}\n\n## Notas\n\n${n.notes||'—'}\n\nSemente: ${n.seed}. Perfil ${n.profile}.\n\n---\n\n${n.npcs.map(n=>this.app.markdown(n)).join('\n\n---\n\n')}`;}
  async click(button){
    const action=button.dataset.enc,index=Number(button.dataset.index||0);
    if(this.busy)return;
    if(action==='uniform-level'){const el=$('#enc-level');if(!el.reportValidity())return;this.config.party.forEach(p=>p.level=Number(el.value));$('#party-fields').innerHTML=this.partyFields();this.pendingChange();return;}
    if(action==='difficulty'){this.config.difficulty=button.dataset.value;$$('[data-enc=difficulty]').forEach(b=>{b.classList.toggle('selected',b===button);b.setAttribute('aria-pressed',b===button);});this.pendingChange();return;}
    if(action==='archive'){this.view=this.view==='archive'?'build':'archive';await this.render();return;}
    if(action==='new'){this.view='build';if(this.encounter){this.previous=this.encounter;this.previousDirty=this.dirty;}this.encounter=null;this.dirty=false;this.pending=false;this.persist();await this.render();return;}
    if(action==='open'){this.encounter=copy(this.saved.find(n=>n.id===button.dataset.id));this.config=copy(this.encounter.config);this.dirty=false;this.pending=false;this.view='build';this.persist();await this.render();return;}
    if(action==='upgrade-jutsus'){const n=await this.app.api('encounter/revise',{encounter:this.encounter,op:'jutsus',settings:{...jutsuDefaults,...this.encounter.config,jutsuSource:'jiraya'}});this.encounter=n;this.config={...this.config,...n.config};this.dirty=true;this.persist();this.renderBuilder();this.app.toast('Adversários atualizados com jutsus do Jiraya. Salve o encontro.');return;}
    if(action==='preview'){this.preview(index);return;}
    if(action==='edit-npc'){this.app.closeModal();this.app.openNpc(copy(this.encounter.npcs[index]));return;}
    if(action==='import'){this.app.importFile();return;}
    if(action==='export'){
      this.app.openModal('Leve o encontro para a sessão.','A exportação inclui o grupo, o orçamento e todas as fichas.',`<div class="export-grid"><button class="export-option" data-enc="json"><span class="export-symbol">{ }</span><span><strong>Encontro JSON</strong><small>Preserva a composição completa para importar depois.</small></span></button><button class="export-option" data-enc="markdown"><span class="export-symbol">M↓</span><span><strong>Documento Markdown</strong><small>Cenário, orçamento e fichas completas dos NPCs.</small></span></button></div>`);return;
    }
    if(action==='json'||action==='markdown'){this.app.download(action==='json'?JSON.stringify(this.encounter,null,2):this.markdown(),`encontro-${this.app.filename(this.encounter)}.${action==='json'?'json':'md'}`,action==='json'?'application/json':'text/markdown;charset=utf-8');this.app.closeModal();return;}
    if(action==='generate'&&!$('#enc-form').reportValidity())return;
    this.busy=true;$('#enc-workspace')?.setAttribute('aria-busy','true');
    $$('#enc-form input,#enc-form select,#enc-notes').forEach(el=>el.disabled=true);
    $$('[data-enc]', $('#enc-workspace')||document).forEach(b=>b.disabled=true);
    try {
      if(action==='generate'){
        if(!$('#enc-form').reportValidity())return;
        const previous=this.encounter;const dirty=this.dirty;
        this.encounter=await this.app.api('encounter/generate',{config:this.config,seed:this.seed});
        this.previous=previous;this.previousDirty=dirty;this.pending=false;this.dirty=true;this.persist();this.renderResult();
        this.app.toast(this.encounter.analysis.matched?'Encontro gerado na dificuldade desejada.':'Encontro gerado. Confira a dificuldade calculada.',false,previous?{key:'undo-encounter',label:'Desfazer'}:null);
      } else if(['update','reroll','remove','add'].includes(action)){
        let changes={};
        if(action==='update'){const level=$(`[data-npc-level="${index}"]`);if(!level.reportValidity())return;changes={level:Number(level.value),class:$(`[data-npc-class="${index}"]`).value,modTier:Number($(`[data-npc-mod="${index}"]`).value)};}
        const current=this.encounter;this.encounter=await this.app.api('encounter/revise',{encounter:current,index,op:action,changes});
        this.previous=current;this.previousDirty=this.dirty;this.dirty=true;this.persist();this.renderResult();this.app.toast('Composição atualizada. Dificuldade recalculada.',false,{key:'undo-encounter',label:'Desfazer'});
      } else if(action==='save')await this.save();
      else if(action==='save-npcs'){const result=await this.app.api('import',{npcs:this.encounter.npcs.map(n=>{const result=copy(n);delete result.id;return result;})});await this.app.refreshLibrary();this.app.toast(`${result.count} NPCs copiados para Meu arquivo.`);}
      else if(action==='delete'){
        this.deleted=this.saved.find(n=>n.id===button.dataset.id);await this.app.api(`encounters/${button.dataset.id}`,undefined,'DELETE');
        if(this.encounter?.id===button.dataset.id){delete this.encounter.id;this.dirty=true;this.persist();}
        await this.loadSaved();this.renderArchive();this.app.toast('Encontro removido.',false,{key:'undo-encounter-delete',label:'Desfazer'});
      }
    } finally {this.busy=false;$('#enc-workspace')?.removeAttribute('aria-busy');$$('#enc-form input,#enc-form select,#enc-notes').forEach(el=>el.disabled=false);$$('[data-enc]', $('#enc-workspace')||document).forEach(b=>b.disabled=false);if(this.encounter){const remove=$('[data-enc=remove]');if(remove&&this.encounter.npcs.length<=1)remove.disabled=true;const add=$('[data-enc=add]');if(add&&this.encounter.npcs.length>=24)add.disabled=true;}}
  }
  undo(){if(!this.previous)return;this.encounter=this.previous;this.previous=null;this.config=copy(this.encounter.config);this.dirty=this.previousDirty;this.pending=false;this.persist();if(location.hash==='#encounters'){this.view='build';this.renderBuilder();}this.app.toast('Composição anterior recuperada.');}
  async undoDelete(){if(!this.deleted)return;await this.app.api('encounters',this.deleted);this.deleted=null;await this.loadSaved();if(this.view==='archive')this.renderArchive();this.app.toast('Encontro restaurado.');}
}
