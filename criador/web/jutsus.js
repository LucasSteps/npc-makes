const esc = value => String(value ?? '').replace(/[&<>"']/g, x => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]));
export const jutsuDefaults = {jutsuSource:'jiraya',jutsuStyle:'Auto',jutsuCount:0,jutsuMedical:false,jutsuSealing:false,jutsuWeapons:false,jutsuTools:false,jutsuAdvanced:false};

export function jutsuOptions(config, encounter=false) {
  const c={...jutsuDefaults,...config}, prefix=encounter?'enc':'cfg', attr=encounter?'data-enc-config':'data-config';
  const select=(key,label,values)=>`<div class="field full"><label for="${prefix}-${key}">${label}</label><select id="${prefix}-${key}" ${attr}="${key}">${Object.entries(values).map(([v,l])=>`<option value="${v}" ${String(c[key])===v?'selected':''}>${l}</option>`).join('')}</select></div>`;
  return `<details class="jutsu-options disclosure" ${encounter?'data-enc-disclosure="jutsus"':''}><summary><span>Jutsus do NPC${encounter?'s':''}</span><span class="chip">Jiraya · 1.413</span></summary><div class="disclosure-body"><p class="helper">O padrão usa nomes e efeitos do PDF. Estas opções orientam o sorteio; os requisitos de cada técnica estão no texto.</p><div class="form-grid">
    ${select('jutsuSource','Fonte das técnicas',{jiraya:'Jutsus-Jiraya.pdf · padrão',freeform:'Freeform · criação personalizada da mesa'})}
    ${select('jutsuStyle','Disciplina',{Auto:'Mista · priorizar a função tática',Ninjutsu:'Ninjutsu',Genjutsu:'Genjutsu',Taijutsu:'Taijutsu',Bukijutsu:'Bukijutsu'})}
    ${select('jutsuCount','Jutsus por NPC',Object.fromEntries([[0,'Automática · 3, 5 ou 7'],...Array.from({length:12},(_,i)=>[i+1,String(i+1)])]))}
    ${[['jutsuMedical','Incluir Medical'],['jutsuSealing','Incluir Fuinjutsu'],['jutsuWeapons','Incluir técnicas que exigem armas'],['jutsuTools','Incluir ferramentas ninja e selos (NT / CS)'],['jutsuAdvanced','Incluir Kinjutsu, combos, finalizadores e Chain']].map(([key,label])=>`<label class="check-label field full"><input id="${prefix}-${key}" type="checkbox" ${attr}="${key}" ${c[key]?'checked':''}>${label}</label>`).join('')}
    </div><p class="helper">Prepare os equipamentos e treinamentos indicados. Lacaio recebe no máximo um jutsu D/C. Custos especiais e conjuração demorada estão disponíveis no catálogo para escolha manual. As opções acima se aplicam ao modo Jiraya.</p><a class="text-link" href="/docs/jutsus" target="_blank" rel="noopener">Critérios de seleção e referências ↗</a></div></details>`;
}

export function sourceLink(item) {
  const id=['jiraya','pack','bingo','kage'].includes(item.sourceId||item.source_id)?item.sourceId||item.source_id:'pack';
  const page=Number(item.sourcePage||item.pdf_page);
  const label=item.source||item.fonte||'Anotação de mesa';
  return Number.isInteger(page)&&page>0?`<a href="/source/${id}#page=${page}" target="_blank" rel="noopener">${esc(label)} ↗</a>`:esc(label);
}

export function sourceBadge(a) {
  const label=a.sourceKind==='book'?'Jutsu do Jiraya':a.sourceKind==='basic'?'Perfil do adversário':a.sourceKind==='freeform'||(!a.sourceKind&&a.review==='profile')?'Freeform · personalizado':a.sourceKind==='custom'?'Personalizado pela mesa':'';
  return label?`<span class="chip ${a.sourceKind==='book'?'book-chip':'manual'}">${label}</span>`:'';
}

export function summaryHtml(a) {
  let summary=a.quickSummary;
  if(!summary&&a.damage&&a.sourceKind!=='book')summary={label:`${a.damage}${a.attack!=null?' - Ataque':a.save?` - ${a.save}`:''}`,detail:'Valores informados na ação. Consulte o efeito completo.'};
  return summary?`<span class="jutsu-summary" title="${esc([summary.detail,summary.note].filter(Boolean).join(' '))}">${esc(summary.label)}</span>`:'';
}

export function originalHtml(a) {
  if(!a.originalDescription||!a.originalName)return '';
  return `<details class="advanced jutsu-original"><summary>Consultar texto original</summary><h5>${esc(a.originalName)}</h5><p class="original-text pre-wrap">${esc(a.originalDescription)}</p></details>`;
}

export function descriptionHtml(a) {
  return `${a.translationVersion?`<p class="translation-label" title="${esc(a.translationMethod)}">Português · tradução assistida</p>`:''}<div class="pre-wrap jutsu-description">${esc(a.description)}</div>${originalHtml(a)}`;
}

export async function localizeJutsus(value,api) {
  const npcs=value?.entity==='encounter'?value.npcs:[value];
  return npcs?.some(n=>n?.actions?.some(a=>a.sourceKind==='book'&&a.translationVersion!=='pt-1'))?await api('localize',value):value;
}

export function selectionNotice(n, encounter=false) {
  if(n.config.kind==='story')return '';
  if(!n.config.jutsuSource||n.config.jutsuSource==='freeform')return `<div class="notice warn jutsu-notice"><strong>Esta ficha usa técnicas freeform.</strong><p>Os nomes foram criados pelo projeto e não identificam jutsus do livro.</p>${encounter?'':`<button class="btn small" data-action="upgrade-jutsus">Substituir por jutsus do Jiraya</button><p class="helper">Preserva a história e os recursos manuais; recalcula a ficha e restaura as reservas.</p>`}</div>`;
  const s=n.jutsuSelection;
  const warnings=Array.isArray(s?.warnings)?s.warnings.slice(0,20):[];
  const composition=s?.strategy==='balanced-1'&&Array.isArray(s.slots)?`<div class="kit-composition"><strong>Kit equilibrado</strong><p>Ranks sorteados: ${'SABCDE'.split('').filter(rank=>s.rankCounts?.[rank]).map(rank=>`${esc(s.rankCounts[rank])} ${rank}`).join(' · ')}.</p><ul>${s.slots.slice(0,12).filter(slot=>slot&&typeof slot==='object').map(slot=>{const action=n.actions.find(a=>a.catalogId&&a.catalogId===slot.catalogId);return action?`<li><strong>${esc(slot.purpose)}:</strong> ${esc(action.name)} · ${esc(action.rank)}${slot.met?'':' (alternativa disponível)'}</li>`:'';}).join('')}</ul><p class="helper">Funções sugeridas pelo efeito base. Confira os alvos e gatilhos da técnica. Técnicas principais buscam o rank máximo; mobilidade e utilidade ficam um rank abaixo.</p>${warnings.map(w=>`<p class="notice warn">${esc(w)}</p>`).join('')}</div>`:'';
  return `<details class="disclosure jutsu-notice" ${s&&(s.selected<s.requested||warnings.length)?'open':''}><summary>Jutsus · referências e regras de uso</summary><div class="disclosure-body"><strong>Jutsus de Jutsus-Jiraya.pdf</strong><p>Descrição em português e original abaixo de cada técnica. O resumo indica o efeito base; dano, resistências e condições são resolvidos pela mesa.</p>${s?`<p class="helper">Sorteio: ${s.selected}/${s.requested} jutsus · limite de rank ${esc(s.maxRank)} · ${s.available} candidatos.${s.selected<s.requested?' Poucas opções compatíveis: ajuste disciplina, natureza ou as opções de equipamento.':''}</p>`:''}${composition}<details><summary>Resumos e referências para a conjuração</summary><p class="helper">REF = Destreza; FOR = Força; CON = Constituição; INT = Inteligência; SAB = Sabedoria; CAR = Carisma. “Ataque + resistência” pode indicar dano no acerto e um efeito adicional com resistência. Bônus e CDs da ficha: use apenas quando o texto pedir; Bukijutsu pode depender da arma.</p><div class="meta-line">${Object.entries(n.stats.attacks).map(([key,x])=>`<span>${esc(key)} · ataque ${x.attack>=0?'+':''}${x.attack} · CD ${x.dc}</span>`).join('')}</div></details></div></details>`;
}
