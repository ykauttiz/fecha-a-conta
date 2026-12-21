"use strict";
/* Interface: atalhos, filtros rápidos e orientação contextual.
   Não modifica lançamentos nem o motor de conciliação. */
(() => {
  const byId=id=>document.getElementById(id);
  const dialog=byId("command-dialog"),search=byId("command-search"),
    results=byId("command-results"),launch=byId("command-open");
  const app=()=>window.FechaApp;
  const isReady=()=>!byId("workspace").hidden;
  const reduced=()=>matchMedia("(prefers-reduced-motion: reduce)").matches;
  const go=(id)=>{
    const target=byId(id);
    if(!target)return;
    target.scrollIntoView({block:"start",behavior:reduced()?"auto":"smooth"});
  };
  const setTheme=theme=>{
    const selector=byId("appearance");
    selector.value=theme;
    selector.dispatchEvent(new Event("change",{bubbles:true}));
  };
  const changeStatus=status=>{
    if(!isReady())return;
    const select=byId("status");
    select.value=status;
    select.dispatchEvent(new Event("input",{bubbles:true}));
    go("results-section");
  };
  const actions=[
    {name:"Abrir exemplo fictício",description:"Experimentar o fechamento sem dados reais",
      keywords:"demo exemplo simular",run:()=>byId("demo").click()},
    {name:"Importar extratos",description:"Adicionar previsão, repasses ou depósitos CSV",
      keywords:"csv arquivo upload importar",run:()=>go("importar")},
    {name:"Visão geral",description:"Revisar métricas e situação da seleção",
      keywords:"dashboard números resumo métricas",requiresData:true,run:()=>go("summary-section")},
    {name:"Análise de lançamentos",description:"Visualizar gráficos e motivos das pendências",
      keywords:"insights gráficos eventos",requiresData:true,run:()=>go("insights")},
    {name:"Conciliação bancária",description:"Comparar repasse declarado e depósito no CSV",
      keywords:"banco depósito financeira",requiresBank:true,run:()=>go("bank-panel")},
    {name:"Filtrar diferenças bancárias",description:"Exibir depósitos diferentes dos repasses declarados",
      keywords:"banco depósito conciliação",requiresBank:true,run:()=>{
        const select=byId("bank-status");select.value="Divergente";
        select.dispatchEvent(new Event("input",{bubbles:true}));
        go("results-section");
      }},
    {name:"Filtrar divergentes",description:"Exibir somente pedidos e lotes com diferença",
      keywords:"diferença investigar pendência",requiresData:true,run:()=>changeStatus("Divergente")},
    {name:"Filtrar pendentes",description:"Exibir grupos que ainda não podem ser comparados",
      keywords:"inconclusivo",requiresData:true,run:()=>changeStatus("Pendente")},
    {name:"Ver todos os grupos",description:"Limpar apenas o filtro de situação",
      keywords:"todos resultados",requiresData:true,run:()=>changeStatus("")},
    {name:"Baixar evidências CSV",description:"Exportar os registros da seleção atual",
      keywords:"relatório exportação",requiresData:true,run:()=>byId("export").click()},
    {name:"Baixar backup JSON",description:"Guardar a sessão no dispositivo",
      keywords:"salvar cópia segurança",requiresData:true,run:()=>byId("save").click()},
    {name:"Ativar tema escuro",description:"Selecionar a aparência noturna",
      keywords:"dark noite",run:()=>setTheme("dark")},
    {name:"Ativar tema claro",description:"Selecionar a aparência clara",
      keywords:"light dia",run:()=>setTheme("light")},
    {name:"Aparência do sistema",description:"Usar a preferência do dispositivo",
      keywords:"auto automático",run:()=>setTheme("system")}
  ];
  const normalized=s=>String(s||"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
  function find(query){
    const needle=normalized(query).trim();
    const available=action=>!action.requiresData||isReady();
    const bankAvailable=action=>!action.requiresBank||(isReady()&&!byId("bank-panel").hidden);
    const list=actions.filter(action=>{
      const haystack=normalized([action.name,action.description,action.keywords].join(" "));
      return !needle||haystack.includes(needle);
    }).map(action=>({...action,disabled:!available(action)||!bankAvailable(action),kind:"action"}));
    if(isReady()&&needle){
      const matches=app()?.searchGroups(needle)||[];
      for(const group of matches.slice(0,6)){
        list.push({kind:"group",name:"Abrir "+group.kind+" "+group.id,
          description:[...group.scope,group.status].filter(Boolean).join(" · "),
          disabled:false,run:()=>app()?.openGroup(group.key)});
      }
    }
    return list.slice(0,18);
  }
  function makeResult(item){
    const button=document.createElement("button");
    button.type="button";
    button.className="command-result";
    button.dataset.kind=item.kind;
    button.disabled=item.disabled;
    const label=document.createElement("span");label.className="command-result-copy";
    const title=document.createElement("strong");title.textContent=item.name;
    const caption=document.createElement("small");caption.textContent=item.disabled ?
      "Disponível após importar ou abrir o exemplo" : item.description;
    label.append(title,caption);
    const symbol=document.createElement("span");
    symbol.className="command-result-arrow";
    symbol.setAttribute("aria-hidden","true");
    symbol.textContent=item.disabled?"—":"↗";
    button.append(label,symbol);
    button.addEventListener("click",()=>{dialog.close();item.run();});
    return button;
  }
  function paint(){
    const items=find(search.value);
    results.replaceChildren();
    for(const item of items)results.append(makeResult(item));
    if(!items.length){
      const empty=document.createElement("p");
      empty.className="command-no-results";
      empty.textContent="Nenhum resultado. Tente um pedido, lote ou outra ação.";
      results.append(empty);
    }
    byId("command-counter").textContent=items.filter(x=>!x.disabled).length+" opção(ões) disponíveis";
  }
  function open(){
    if(dialog.open)return;
    search.value="";
    paint();
    dialog.showModal();
    search.focus();
  }
  launch.addEventListener("click",open);
  byId("command-close").addEventListener("click",()=>dialog.close());
  dialog.addEventListener("click",event=>{if(event.target===dialog)dialog.close();});
  search.addEventListener("input",paint);
  search.addEventListener("keydown",event=>{
    if(event.key==="ArrowDown"){
      const first=results.querySelector("button:not(:disabled)");
      if(first){event.preventDefault();first.focus();}
    }else if(event.key==="Enter"){
      const first=results.querySelector("button:not(:disabled)");
      if(first){event.preventDefault();first.click();}
    }
  });
  results.addEventListener("keydown",event=>{
    if(event.key!=="ArrowDown"&&event.key!=="ArrowUp")return;
    const buttons=[...results.querySelectorAll("button:not(:disabled)")];
    const current=buttons.indexOf(document.activeElement);
    if(current===-1)return;
    event.preventDefault();
    const next=(current+(event.key==="ArrowDown"?1:buttons.length-1))%buttons.length;
    buttons[next].focus();
  });
  const editing=el=>!!el&&(el.matches?.("input,textarea,select,[contenteditable=true]")||
    !!el.closest?.("[contenteditable=true]"));
  document.addEventListener("keydown",event=>{
    const key=event.key.toLowerCase();
    if((event.ctrlKey||event.metaKey)&&key==="k"){
      event.preventDefault();open();return;
    }
    if(key==="/"&&!event.altKey&&!event.ctrlKey&&!event.metaKey&&!editing(document.activeElement)&&!dialog.open){
      event.preventDefault();open();
    }
  });
  const quick=[...document.querySelectorAll("[data-quick-status]")];
  const syncQuick=()=>{
    const status=byId("status").value;
    for(const button of quick){
      const selected=button.dataset.quickStatus===status;
      button.setAttribute("aria-pressed",String(selected));
    }
  };
  for(const button of quick){
    button.addEventListener("click",()=>changeStatus(button.dataset.quickStatus));
  }
  byId("status").addEventListener("input",syncQuick);
  function paintAttention(){
    if(!isReady())return;
    const list=app()?.getFilteredGroups()||[];
    const abs=n=>n<0n?-n:n;
    const differences=[];
    for(const group of list){
      if(group.status==="Divergente"&&group.difference!==null)
        differences.push({group,origin:"repasse declarado",value:group.difference});
      if(group.bankStatus==="Divergente"&&group.bankDifference!==null)
        differences.push({group,origin:"depósito informado no banco",value:group.bankDifference});
    }
    differences.sort((a,b)=>{
      const aa=abs(a.value),bb=abs(b.value);
      return aa===bb?0:aa>bb?-1:1;
    });
    const priority=differences[0];
    const pending=list.filter(g=>g.status==="Pendente"||g.bankStatus==="Pendente");
    const heading=byId("attention-title"),copy=byId("attention-desc"),
      button=byId("attention-action"),panel=byId("attention-panel");
    panel.dataset.state=priority?"divergent":pending.length?"pending":"clear";
    if(priority){
      heading.textContent=differences.length+" divergência(s) na seleção";
      copy.textContent="Prioridade: "+priority.group.kind.toLowerCase()+" "+priority.group.id+
        " · "+priority.origin+" · diferença absoluta de "+Book.money(abs(priority.value))+
        ". Consulte os lançamentos originais antes de tirar conclusões.";
      button.hidden=false;button.textContent="Investigar "+priority.group.kind.toLowerCase()+" "+priority.group.id;
      button.onclick=()=>app()?.openGroup(priority.group.key);
    }else if(pending.length){
      heading.textContent=pending.length+" grupo(s) com verificação pendente";
      copy.textContent="Há registros sem comparação conclusiva na plataforma ou no CSV bancário.";
      button.hidden=false;button.textContent="Examinar pendências";
      button.onclick=()=>{
        const group=pending[0];
        if(group.status==="Pendente")changeStatus("Pendente");
        else app()?.openGroup(group.key);
      };
    }else{
      heading.textContent=list.length?"Sem divergências na seleção":"Nenhum grupo selecionado";
      copy.textContent=list.length?"Os dados disponíveis não indicaram diferenças nos grupos comparáveis. Isso não confirma depósitos bancários automaticamente.":"Altere os filtros para consultar outros registros.";
      button.hidden=true;
    }
    syncQuick();
  }
  function syncNavigation(){
    const ready=isReady(),bank=ready&&!byId("bank-panel").hidden;
    for(const link of document.querySelectorAll(".project-nav a[href^='#']")){
      const target=link.getAttribute("href");
      const requiresData=!["#main","#importar"].includes(target);
      link.hidden=requiresData&&(!ready||(target==="#bank-panel"&&!bank));
    }
  }
  window.addEventListener("fecha:render",()=>{
    paintAttention();
    syncNavigation();
  });
  syncQuick();
  syncNavigation();
})();

// Only the two fictional receipts change here. User imports stay in the workspace.
(() => {
  const flip = document.getElementById("receipt-flip");
  const ticket = flip.closest(".receipt");
  const lines = [...ticket.querySelectorAll("dt,dd")];
  const total = ticket.querySelector(".net");
  const bars = ticket.querySelector(".breakdown");
  const original = {
    title:ticket.querySelector("strong").textContent,
    lines:lines.map(node => node.textContent),
    label:total.firstChild.nodeValue,
    value:total.querySelector("b").textContent
  };
  const alternative = {
    title:"Do pedido ao banco",
    lines:["Previsto","R$ 40,00","Repasse","R$ 38,50","Depósito","R$ 38,00"],
    label:"A menos ",value:"R$ 2,00"
  };
  let second = false;
  let turn;
  flip.addEventListener("click", () => {
    second = !second;
    const data = second ? alternative : original;
    const id = second ? "0019" : "0017";
    ticket.querySelector(".ticket-code span").textContent = "FC / " + id;
    ticket.querySelector("strong").textContent = data.title;
    ticket.querySelector("small").textContent = "Exemplo · pedido " + id;
    lines.forEach((node,index) => node.textContent = data.lines[index]);
    total.firstChild.nodeValue = data.label;
    total.querySelector("b").textContent = data.value;
    bars.classList.toggle("deposit-example",second);
    flip.textContent = "Ver pedido " + (second ? "0017" : "0019") + " ↗";
    turn?.cancel();
    if (matchMedia("(prefers-reduced-motion: no-preference)").matches && ticket.animate) {
      turn = ticket.animate([
        {transform:"perspective(800px) rotateY(-22deg) translateY(6px)",opacity:.65},
        {transform:"perspective(800px) rotateY(3deg) translateY(-2px)",offset:.74},
        {transform:getComputedStyle(ticket).transform}
      ],{duration:450,easing:"ease-out"});
    }
  });
})();
