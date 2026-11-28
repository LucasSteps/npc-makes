const $ = (s,root=document)=>root.querySelector(s);
const $$ = (s,root=document)=>[...root.querySelectorAll(s)];
const copy = x=>structuredClone(x);
const classes={Minion:'Lacaio',Standard:'Padrão',Elite:'Elite',Solo:'Chefe solo'};
const uses={vai:'Vão ser usadas',pode:'Podem ser usadas'};
const statuses={planejada:'Planejada',jogada:'Jogada'};

export class SessionStudio {
  constructor(app) {
    this.app=app;this.saved=[];this.current=null;this.query='';this.pickQuery='';this.deleted=null;
    document.addEventListener('click',event=>{
      const button=event.target.closest('[data-ses]');
      if(button&&!button.disabled)this.click(button).catch(error=>this.app.toast(error.message,true));
    });
    document.addEventListener('change',event=>{
      const el=event.target;
      if(el.matches('[data-ses-note]'))this.setNote(el).catch(error=>this.app.toast(error.message,true));
    });
    document.addEventListener('input',event=>{
      const el=event.target;
      if(el.id==='ses-search'){this.query=el.value;this.renderCards();}
      if(el.id==='ses-pick-search'){this.pickQuery=el.value;this.renderPickList();}
    });
  }
  get esc(){return this.app.esc;}
  session(){return this.saved.find(s=>s.id===this.current)||null;}
  npcFor(entry){
    const saved=this.app.saved();
    return saved.find(n=>n.id===entry.npcId)||(entry.seed?saved.find(n=>n.seed===entry.seed):null)||null;
  }
  async loadSaved(){this.saved=(await this.app.api('sessions')).sessions;}
  async render(){
    await this.loadSaved();
    if(this.current&&!this.session())this.current=null;
    if(this.current)this.renderSession();else this.renderList();
  }
  label(s){return `${s.number!=null?`Sessão ${String(s.number).padStart(2,'0')} · `:''}${s.name}`;}
  counts(s){
    const found=s.entries.filter(e=>this.npcFor(e));
    return {vai:found.filter(e=>e.use==='vai').length,pode:found.filter(e=>e.use==='pode').length,missing:s.entries.length-found.length};
  }
  renderList(){
    $('#main').innerHTML=this.app.heading('','Sessões',`${this.saved.length} sessão(ões) · as fichas de cada mesa num só lugar`,`<div class="toolbar-actions"><button class="btn primary" data-ses="new">Nova sessão</button></div>`)+
      `<div class="filter-bar library-toolbar"><label class="search-field"><input id="ses-search" aria-label="Buscar sessões" placeholder="Buscar sessão ou NPC" value="${this.esc(this.query)}"></label></div><div id="ses-cards"></div>`;
    this.renderCards();
  }
  renderCards(){
    const el=$('#ses-cards');if(!el)return;
    const q=this.app.fold(this.query);
    const items=this.saved.filter(s=>this.app.fold([this.label(s),s.campaign,s.notes,...s.entries.map(e=>this.npcFor(e)?.name)].join(' ')).includes(q));
    el.innerHTML=items.length?`<div class="library-grid session-grid">${items.map(s=>{const c=this.counts(s);return `<article class="npc-card session-card" aria-label="${this.esc(this.label(s))}">
      <div class="npc-card-top"><span class="tiny">${s.number!=null?`SESSÃO ${String(s.number).padStart(2,'0')}`:'SESSÃO'} · ${this.esc(statuses[s.status]||s.status).toUpperCase()}${s.date?` · ${this.esc(s.date)}`:''}</span><h2><button data-ses="open" data-id="${this.esc(s.id)}" title="Abrir ${this.esc(s.name)}">${this.esc(s.name)}</button></h2>${s.campaign?`<p>${this.esc(s.campaign)}</p>`:''}</div>
      <div class="npc-card-body"><div class="card-stats"><span><strong>${c.vai}</strong> vão</span><span><strong>${c.pode}</strong> podem</span>${c.missing?`<span class="session-missing"><strong>${c.missing}</strong> fora do arquivo</span>`:''}</div></div>
    </article>`;}).join('')}</div>`:`<div class="empty"><h2>${this.saved.length?'Nenhuma sessão encontrada':'Nenhuma sessão ainda'}</h2><p>${this.saved.length?'Tente outro nome.':'Crie uma sessão e escolha as fichas que vão ou podem ser usadas nela.'}</p><button class="btn primary" data-ses="new">Nova sessão</button></div>`;
  }
  entryRow(entry,index){
    const n=this.npcFor(entry),e=this.esc;
    const toggle=`<div class="segmented session-use" role="group" aria-label="Uso na sessão">${Object.entries({vai:'Vai',pode:'Pode'}).map(([k,l])=>`<button data-ses="use" data-index="${index}" data-value="${k}" class="${entry.use===k?'selected':''}" aria-pressed="${entry.use===k}">${l}</button>`).join('')}</div>`;
    const note=`<input class="session-note" data-ses-note data-index="${index}" maxlength="500" placeholder="Cena ou papel na sessão" aria-label="Nota sobre ${e(n?.name||entry.seed)}" value="${e(entry.note)}">`;
    const remove=`<button class="btn small ghost" data-ses="remove" data-index="${index}" aria-label="Tirar ${e(n?.name||entry.seed)} da sessão" title="Tirar da sessão">×</button>`;
    if(!n)return `<article class="session-entry missing"><div class="session-entry-name"><strong>Ficha não encontrada no arquivo</strong><small>Semente ${e(entry.seed||'—')} · importe a ficha para ela voltar a aparecer aqui.</small></div>${note}${toggle}${remove}</article>`;
    const c=n.config,s=n.stats;
    return `<article class="session-entry"><div class="session-entry-name"><button class="text-link" data-ses="open-npc" data-id="${e(n.id)}" title="Abrir ficha de ${e(n.name)}"><strong>${e(n.name)}</strong></button><small>${e(n.title)}</small></div>
      <div class="session-entry-stats"><span class="tiny">${c.kind==='story'?'NARRATIVO':`NÍV. ${c.level} · ${e(classes[c.class]||c.class).toUpperCase()} · RANK ${e(c.rank)}`}</span>${c.kind==='story'?'':`<span><strong>${s.hp}</strong> HP · <strong>${s.cp}</strong> CP · <strong>${s.ac}</strong> AC</span>`}</div>
      ${note}${toggle}${remove}</article>`;
  }
  renderSession(){
    const s=this.session(),e=this.esc;
    const groups=Object.keys(uses).map(use=>{
      const rows=s.entries.map((entry,i)=>[entry,i]).filter(([entry])=>entry.use===use);
      return `<section class="session-group"><div class="section-heading"><h3>${uses[use]} <span class="counter">${rows.length}</span></h3></div>${rows.length?rows.map(([entry,i])=>this.entryRow(entry,i)).join(''):`<p class="helper">${use==='vai'?'Nenhuma ficha marcada como certa. Use “Vai” nas fichas que entram com certeza.':'Nenhuma ficha de reserva.'}</p>`}</section>`;
    }).join('');
    $('#main').innerHTML=this.app.heading('',e(s.name),`${s.number!=null?`Sessão ${String(s.number).padStart(2,'0')} · `:''}${e(statuses[s.status]||s.status)}${s.date?` · ${e(s.date)}`:''}${s.campaign?` · ${e(s.campaign)}`:''}`,
      `<div class="toolbar-actions"><button class="btn" data-ses="back">Todas as sessões</button><button class="btn" data-ses="edit">Editar sessão</button><details class="action-menu"><summary class="btn" aria-label="Mais ações da sessão">Mais <span aria-hidden="true">⌄</span></summary><div class="menu-items"><button class="btn" data-ses="export">Exportar sessão</button><button class="btn danger" data-ses="delete">Excluir sessão</button></div></details><button class="btn primary" data-ses="pick">Adicionar fichas</button></div>`)+
      `${s.notes?`<div class="story-block session-notes"><p>${e(s.notes)}</p></div>`:''}${s.entries.length?groups:`<div class="empty"><h2>Sessão sem fichas</h2><p>Escolha no arquivo as fichas que vão ou podem ser usadas nesta mesa.</p><button class="btn primary" data-ses="pick">Adicionar fichas</button></div>`}`;
  }
  async store(session,message){
    const result=await this.app.api('sessions',session);
    const index=this.saved.findIndex(x=>x.id===result.id);
    if(index>=0)this.saved[index]=result;else this.saved.push(result);
    this.current=result.id;
    if(message)this.app.toast(message);
    return result;
  }
  form(s={}){
    return `<form id="ses-form"><div class="field"><label for="ses-name">Nome</label><input id="ses-name" name="name" required maxlength="90" value="${this.esc(s.name||'')}" placeholder="Ex.: Busca por Suzu"></div>
      <div class="form-grid"><div class="field"><label for="ses-number">Número</label><input id="ses-number" name="number" type="number" min="0" max="9999" value="${s.number??''}"></div>
      <div class="field"><label for="ses-status">Situação</label><select id="ses-status" name="status">${Object.entries(statuses).map(([k,l])=>`<option value="${k}" ${(s.status||'planejada')===k?'selected':''}>${l}</option>`).join('')}</select></div>
      <div class="field"><label for="ses-date">Data</label><input id="ses-date" name="date" maxlength="40" value="${this.esc(s.date||'')}" placeholder="Opcional"></div>
      <div class="field"><label for="ses-campaign">Campanha</label><input id="ses-campaign" name="campaign" maxlength="90" value="${this.esc(s.campaign||'')}" placeholder="Opcional"></div></div>
      <div class="field" style="margin-top:14px"><label for="ses-notes">Notas</label><textarea id="ses-notes" name="notes" maxlength="12000" placeholder="Resumo das cenas, lembretes…">${this.esc(s.notes||'')}</textarea></div></form>`;
  }
  values(){
    const form=$('#ses-form');if(!form.reportValidity())return null;
    const v=Object.fromEntries(new FormData(form));
    return {name:v.name.trim(),number:v.number===''?null:Number(v.number),status:v.status,date:v.date.trim(),campaign:v.campaign.trim(),notes:v.notes};
  }
  pickRows(){
    const s=this.session(),taken=new Set(s.entries.map(e=>this.npcFor(e)?.id).filter(Boolean)),q=this.app.fold(this.pickQuery);
    return this.app.saved().filter(n=>!taken.has(n.id)&&this.app.fold([n.name,n.title,n.campaign,n.tags,n.config.clan].join(' ')).includes(q));
  }
  renderPickList(){
    const el=$('#ses-pick-list');if(!el)return;
    const checked=new Set($$('[name=ses-pick]:checked').map(x=>x.value));
    const rows=this.pickRows();
    el.innerHTML=rows.length?rows.map(n=>`<label class="check-label session-pick"><input type="checkbox" name="ses-pick" value="${this.esc(n.id)}" ${checked.has(n.id)?'checked':''}><span><strong>${this.esc(n.name)}</strong><small>${this.esc(n.config.kind==='story'?'Narrativo':`Nível ${n.config.level} · ${classes[n.config.class]||n.config.class}`)}${n.campaign?` · ${this.esc(n.campaign)}`:''}</small></span></label>`).join(''):'<p class="helper">Nenhuma ficha disponível com esse filtro. As fichas já incluídas não aparecem aqui.</p>';
  }
  async click(b){
    const a=b.dataset.ses,s=this.session();
    if(a==='new'){this.app.openModal('Nova sessão','Depois escolha as fichas que vão ou podem ser usadas.',this.form({status:'planejada',campaign:this.saved[0]?.campaign||''}),`<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-ses="create">Criar sessão</button>`);return;}
    if(a==='create'){const v=this.values();if(!v)return;await this.store({entity:'session',schemaVersion:1,...v,entries:[]},'Sessão criada.');this.app.closeModal();this.renderSession();return;}
    if(a==='open'){this.current=b.dataset.id;this.renderSession();window.scrollTo({top:0});return;}
    if(a==='back'){this.current=null;this.renderList();return;}
    if(a==='open-npc'){this.app.openSaved(b.dataset.id);return;}
    if(!s)return;
    if(a==='edit'){this.app.openModal('Editar sessão','',this.form(s),`<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-ses="save-edit">Salvar</button>`);return;}
    if(a==='save-edit'){const v=this.values();if(!v)return;await this.store({...copy(s),...v},'Sessão atualizada.');this.app.closeModal();this.renderSession();return;}
    if(a==='pick'){
      this.pickQuery='';
      this.app.openModal('Adicionar fichas',this.label(s),`<div class="filter-bar"><label class="search-field"><input id="ses-pick-search" aria-label="Buscar fichas" placeholder="Nome, campanha, tags ou clã"></label><div class="segmented session-use" role="group" aria-label="Usar como"><button type="button" data-ses="pick-use" data-value="vai" aria-pressed="false">Vai ser usada</button><button type="button" data-ses="pick-use" data-value="pode" class="selected" aria-pressed="true">Pode ser usada</button></div></div><div id="ses-pick-list" class="session-pick-list"></div>`,`<button class="btn" data-action="close-modal">Cancelar</button><button class="btn primary" data-ses="add">Adicionar selecionadas</button>`);
      this.renderPickList();$('#ses-pick-search').focus();return;
    }
    if(a==='pick-use'){$$('[data-ses=pick-use]').forEach(x=>{const on=x===b;x.classList.toggle('selected',on);x.setAttribute('aria-pressed',on);});return;}
    if(a==='add'){
      const ids=$$('[name=ses-pick]:checked').map(x=>x.value);
      if(!ids.length)throw Error('Marque ao menos uma ficha.');
      const use=$('[data-ses=pick-use].selected')?.dataset.value||'pode';
      const next=copy(s),saved=this.app.saved();
      ids.forEach(id=>{const n=saved.find(x=>x.id===id);next.entries.push({npcId:id,seed:n?.seed||null,use,note:''});});
      await this.store(next,`${ids.length} ficha(s) adicionada(s).`);this.app.closeModal();this.renderSession();return;
    }
    if(a==='use'){const next=copy(s);next.entries[Number(b.dataset.index)].use=b.dataset.value;await this.store(next);this.renderSession();return;}
    if(a==='remove'){const next=copy(s);next.entries.splice(Number(b.dataset.index),1);await this.store(next,'Ficha retirada da sessão. Ela continua no arquivo.');this.renderSession();return;}
    if(a==='export'){
      // The NPC ids travel with the file so the importer can relink the copies it creates.
      const session=copy(s);['id','createdAt','updatedAt'].forEach(k=>delete session[k]);
      session.entries=s.entries.map(e=>({...e,npcId:this.npcFor(e)?.id||null}));
      const npcs=s.entries.map(e=>this.npcFor(e)).filter(Boolean).map(n=>{const x=copy(n);delete x.createdAt;delete x.updatedAt;return x;});
      this.app.download(JSON.stringify({npcs,sessions:[session]},null,2),`sessao-${this.app.fold(this.label(s)).replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')||'bingo'}.json`);
      return;
    }
    if(a==='delete'){
      this.deleted=copy(s);await this.app.api(`sessions/${s.id}`,undefined,'DELETE');
      this.saved=this.saved.filter(x=>x.id!==s.id);this.current=null;this.renderList();
      this.app.toast('Sessão excluída. As fichas continuam no arquivo.',false,{key:'undo-session-delete',label:'Desfazer'});return;
    }
  }
  async undoDelete(){
    if(!this.deleted)return;
    const restored=this.deleted;this.deleted=null;
    await this.store(restored,'Sessão restaurada.');
    if(location.hash==='#sessions')this.renderSession();
  }
  async setNote(el){
    const s=this.session();if(!s)return;
    const next=copy(s);next.entries[Number(el.dataset.index)].note=el.value;
    await this.store(next);
  }
}
