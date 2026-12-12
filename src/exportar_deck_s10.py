from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics as fm
import json,html
import os
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'saidas/s10';R.mkdir(parents=True,exist_ok=True); W,H=1280,720
import reportlab
fontes=Path(reportlab.__file__).parent/'fonts'
for k,n in [('r','Vera.ttf'),('b','VeraBd.ttf'),('h','Vera.ttf')]:
    fm.registerFont(TTFont(k,str(fontes/n)))
pdf=canvas.Canvas(str(R/'Board_Vitaliza.pdf'),pagesize=(W,H));pdf.setTitle('Grupo 01 | Vitaliza | Plano de inteligência de retenção');pdf.setAuthor('Revisão técnica solicitada por John; aceite do grupo pendente')
ink='#15382F';green='#14684F';muted='#46645B';bg='#F5F4EB';light='#DCEFE1';och='#F2D895';line='#B6C9BC';white='#FFFFFF';orange='#995023';slides=[];sv=[]
def rect(x,y,w,h,c):
 pdf.setFillColor(HexColor(c));pdf.rect(x,H-y-h,w,h,stroke=0,fill=1);sv.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def text(x,y,s,size=22,font='r',color=ink):
 assert fm.stringWidth(s,font,size)<=W-x-12,(s,x,size)
 pdf.setFont(font,size);pdf.setFillColor(HexColor(color));pdf.drawString(x,H-y,s)
 sv.append(f'<text x="{x}" y="{y}" font-family="{("Georgia,serif" if font=="h" else "Arial,sans-serif")}" font-size="{size}" font-weight="{700 if font=="b" else 400}" fill="{color}">{escape(s)}</text>')
def wrap(x,y,s,w,size=22,lh=30,font='r',color=ink):
 words=s.split();ss=''
 for word in words:
  nxt=(ss+' '+word).strip()
  if ss and fm.stringWidth(nxt,font,size)>w:text(x,y,ss,size,font,color);y+=lh;ss=word
  else:ss=nxt
 if ss:text(x,y,ss,size,font,color);y+=lh
 return y
mint='#B2E9C2'; pale='#E6EFE5'; gold='#E2BD76'; grey='#D8E1D5'; ivory='#FAF9F0'; slides=[]; titles=[]; notes=[]
def frame(n,section,title,dark=False):
 sv.clear();rect(0,0,W,H,ink if dark else ivory)
 c=mint if dark else green
 text(57,52,'VITALIZA',20,'b',c);text(162,51,'/   INTELIGÊNCIA DE RETENÇÃO',16,'b',c)
 text(886,51,section.upper(),16,'b',c);text(1166,51,f'{n:02d} / 06',16,'b',c)
 rect(57,72,1166,1,'#4B7263' if dark else line);titles.append(title)
def headline(t):text(57,144,t,43,'h')
def out(foot,note,dark=False):
 c='#BDCDC2' if dark else muted
 rect(57,655,1166,1,'#4B7263' if dark else line)
 text(57,684,foot,15,'r',c)
 slides.append('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" role="img" aria-label="'+html.escape(titles[-1],quote=True)+'">'+''.join(sv)+'</svg>');notes.append(note);pdf.showPage()
def stat(x,y,val,label,caption):
 text(x,y,val,58,'h',mint);text(x,y+45,label,24,'b',white);wrap(x,y+80,caption,335,20,27,'r','#D6E4DB')
def tabrow(y,label,a,b,height):
 text(64,y,label,21,'b',ink)
 for x,w,v in [(302,380,a),(717,496,b)]:wrap(x,y,v,w,22,28)
 rect(57,y+height-24,1166,1,line)
d=json.loads((ROOT/'dados/saidas/s10/resultados.json').read_text())
def br(v,k=0):
 return f'{v:,.{k}f}'.replace(',','_').replace('.',',').replace('_','.')
def table(headers,rows,widths,top=225,step=65):
 x0=58
 for col,(label,width) in enumerate(zip(headers,widths)):
  text(x0,top,label,17,'b',green);x0+=width
 for i,row in enumerate(rows):
  y=top+53+i*step
  rect(57,y-33,1166,1,line)
  x0=58
  for j,(value,width) in enumerate(zip(row,widths)):
   wrap(x0,y,value,width-13,21,25,'b' if j==0 else 'r')
   x0+=width

# Este trecho usa os auxiliares comuns preservados do gerador V1.
def aviso(dark=False):
    text(58,102,'CASE V1 | PROPOSTA PARA REVISÃO CONJUNTA',15,'b',mint if dark else orange)

def fechar(fonte,nota,dark=False):
    out(fonte,nota,dark)

frame(1,'Diagnóstico','O case V1 tem 14.753 pagantes no corte',True);aviso(True)
text(58,166,'O case V1 tem 14.753 pagantes no corte',46,'h',white)
wrap(58,220,'Primeiro, entender como os assinantes usam a Vitaliza. Depois, relacionar esses padrões à saída e ao valor de uma intervenção.',1150,26,35,'r',white)
stat(58,390,'14.753','Pagantes no corte','Carteira reconstruída em 30/09/2026, sem contas de teste.')
stat(467,390,'714','Expirações em setembro','Entre 14.319 pagantes no início do mês: 4,99% de churn.')
stat(869,390,'R$ 20,8 mil','Valor mensal associado','Última cobrança líquida equivalente dos que saíram; não é perda futura garantida.')
wrap(58,595,'Referência definida: case V1. CAC de R$ 118; teto de CRM de R$ 40 mil/mês.',1140,19,25,'b',mint)
fechar('Fontes: docs/enunciado.md; src/analise_s10.py; notebook 09, diagnóstico. Corte: 30/09/2026.',
 'John confirmou o case V1 como referência. A comparação considera os originais e o enunciado versionados na main oficial. A referência não está pendente. Hipóteses de intervenção, público e custos dependem da discussão conjunta.',True)

frame(2,'Assinantes','Quatro padrões de uso orientam as hipóteses');aviso()
headline('Quatro padrões de uso orientam as hipóteses')
wrap(58,193,'Nomes descritivos propostos; chaves da S5 preservadas. Risco e valor entram depois do comportamento.',1150,21,28)
perfil={p['nome']:p for p in d['personas']}
rows=[]
for nome,rotulo,desc in [
 ('Adormecidos','Baixa atividade','2 dias ativos/90; recência de 36,8 dias.'),
 ('Rotina em casa','Predomínio de vídeo','24 dias ativos/90; 85,7% de vídeo.'),
 ('Rua e ritmo','Predomínio ao ar livre','26 dias ativos/90; 19,2% de vídeo.'),
 ('Novatos','Menor tempo de assinatura','38 dias de assinatura; frequência relativa 32,4%.')]:
    p=perfil[nome]
    rows.append((rotulo,br(p['n'])+' / '+br(100*p['n']/14753,1)+'%',desc,
                 br(100*p['risco'],1)+'% / R$ '+br(p['contrib'],2)))
table(['Padrão observado','Pessoas / base','Comportamento (medianas)','Risco / valor¹'],rows,[290,195,420,255],270,64)
wrap(58,590,'Ajuste após o feedback: uso antes de dinheiro. Vídeo não comprova treino em casa; baixa atividade não comprova sleeping dog.',1150,20,27)
fechar('Fontes: anexos/exploracao/personas_comportamento.csv; notebook 09. ¹ Score médio 60d / contribuição mensal por pessoa.',
 'Distribuições, ausências, extremos e correlações são examinados antes do K-Means. A silhueta é baixa; os grupos são cortes exploratórios de um contínuo. Novatos tem 492 pessoas com ao menos 90 dias; o rótulo não define onboarding. Dados históricos e necessidades hipotéticas não são confundidos. Nomes e estratégia aguardam discussão conjunta.')

frame(3,'As duas apostas','Comparar alcance antes de escolher o caminho');aviso()
headline('Comparar alcance antes de escolher o caminho')
table(['Critério','A / Oferta ao cancelar no site','B / Prevenção por sinais de uso'],[
 ('Alcance observado','1.118 de 3.389 expirações ocorreram pelo site (junho a setembro). Efeito da oferta desconhecido.','Também pode alcançar clientes das lojas. O score prioriza risco, não resposta ao contato.'),
 ('Prazo proposto','Quatro semanas para instrumentar, sortear e começar o teste.','Seis semanas para validar dados e iniciar. Primeira leitura ao fim da semana 10.'),
 ('Risco e alternativa','67% das expirações foram nas lojas, fora da tela do site.','Contato pode causar dano; manter controle. Pouco uso não identifica sozinho os que não devem ser contatados.'),
 ('Investimento','Custo e retorno do caminho completo não estimados nesta base.','R$ 411,04 cobre apenas a coorte demonstrativa; não cobre o plano de tecnologia.')
 ],[210,462,492],225,95)
fechar('Fontes: case V1, enunciado §2; proposta herdada da revisão local. Prazos e custos exigem validação.',
 'A comparação preserva o alcance observado do case V1. Prazos e custos de implementação não foram medidos. O investimento incremental do piloto não representa automaticamente toda a engenharia e infraestrutura. Nenhum caminho foi aprovado nesta revisão.')

frame(4,'Proposta condicional','Validar o público antes de aprovar o piloto');aviso()
headline('Validar o público antes de aprovar o piloto')
wrap(58,198,'Recorte herdado: persona Novatos e score ≥ 20,67%. São 736 elegíveis; 75 já têm pelo menos 90 dias de assinatura. O grupo precisa decidir se pretende onboarding ou outra intervenção.',1150,23,31)
table(['Etapa proposta','Critério de avanço'],[
 ('Antes de iniciar','Confirmar público, custo dos erros e threshold. O percentil 80 é o critério técnico herdado, sem nova aprovação coletiva.'),
 ('Semanas 1 a 6','Atualizar ativos e consentimentos. Rever briefing; sortear 1:1 apenas após validar a coorte. 368/368 é simulação, sem envio.'),
 ('Semanas 7 a 10','Observar 30 dias completos por pessoa; relatar efeito e incerteza. Um teste pequeno pode não resolver a decisão de escala.')
 ],[280,880],345,75)
fechar('Fonte: notebook 09 e src/analise_s10.py. Teste histórico: precisão 31,2%; recall 66,1%; AUC 0,872. Público e threshold pendentes.',
 'Score prevê expiração em 60 dias; o experimento mede expiração em 30 dias. Não confundir os horizontes. O antes/depois do threshold nas aulas de 24 e 26/11 não foi localizado; não é reconstruído artificialmente. Manter os 736 preserva comparabilidade; filtrar os 75 exige refazer conta, exemplos e sorteio.')

frame(5,'Economia do piloto','O cenário central ainda tem saldo negativo');aviso()
headline('O cenário central ainda tem saldo negativo')
n=d['elegiveis']//2; margin=d['contrib'];cost=400+.03*n;a=d['campanha']['desafio']
wrap(58,198,f'{n} tratados × ganho absoluto de retenção × R$ {br(margin,2)}/mês × 3 meses adicionais. Custo de R$ {br(cost,2)}. Horizonte, custos e transporte do efeito são hipóteses pendentes.',1150,22,30)
rows=[]
for tag,rate in [('Inferior',a['lo']),('Central',a['efeito']),('Superior',a['hi'])]:
    benefit=n*rate*margin*3
    rows.append((tag,br(rate*100,2)+' p.p.',br(n*rate,2),'R$ '+br(benefit-cost,2),br(100*(benefit-cost)/cost,1)+'%'))
table(['Sensibilidade¹','Efeito','Retidos extras','Saldo','ROI'],rows,[260,202,236,276,185],310,58)
wrap(58,550,'Equilíbrio: 1,19 p.p. de ganho. O efeito geral de agosto não foi demonstrado nesta coorte. Uma decisão de aprendizado precisa ser aprovada como tal.',1145,23,31)
fechar('Fonte: ROI_Vitaliza.xlsx, abas Agosto, Premissas e Cenarios. ¹ Intervalo exploratório de agosto; não previsão da coorte.',
 'R$ 400 preparação/revisão + 368 × (R$ 0,01 e-mail + R$ 0,02 IA). Receita e contribuição são distintas. A planilha da revisão local foi preservada byte a byte. Não inclui custos completos de tecnologia. Custos e horizonte pendentes; não se tratam os limites do intervalo de agosto como certeza para a nova população.')

frame(6,'Riscos e confirmações','Fechar as evidências antes de ampliar',True);aviso(True)
text(58,156,'Fechar as evidências antes de ampliar',46,'h',white)
for y,title,body in [
 (225,'Evidências','Usar os originais do case V1 e conferir as contas. A preparação e os agrupamentos preservam as contribuições da main oficial.'),
 (325,'Discussão conjunta','Repassar a narrativa inteira no sábado, como sugerido por Kiril. Incorporar apenas o que o grupo validar, com evidência nos anexos A/B.'),
 (425,'Efeito e dano','Comparar grupos sorteados, queixas e descadastros. Só ampliar com evidência de benefício acima do equilíbrio; inconclusivo exige nova decisão.'),
 (540,'Contingência','Se a prevenção causar dano ou os sinais chegarem tarde, suspender e deliberar sobre teste reativo com controle próprio.')]:
 text(58,y,title,25,'b',mint);wrap(340,y,body,870,22,29,'r',white)
fechar('Proposta para discussão conjunta. Pendências: docs/entregas/revisao_conjunta_s10.md. Nenhum envio realizado.',
 'Esta revisão é técnica, solicitada por John e preparada com Codex. A sugestão de Kiril foi compartilhada por John; a reunião e as decisões não são apresentadas como realizadas. Evidências automatizadas, conferência humana e aceite coletivo são registros distintos. Manter A como contingência continua proposta.',True)

pdf.save()
markup=''.join('<article id="s'+str(i)+'" aria-label="Slide '+str(i)+' de 6">'+svg+'</article>' for i,svg in enumerate(slides,1))
notesmarkup=''.join('<p data-note="'+str(i)+'">'+html.escape(v)+'</p>' for i,v in enumerate(notes,1))
page='''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Vitaliza | Inteligência de Retenção</title><style>*{box-sizing:border-box}body{margin:0;background:#10251f;color:#fff;font:16px Arial,sans-serif}main{height:calc(100dvh - 58px);display:grid;place-items:center}article{width:min(100vw,calc((100dvh - 58px)*16/9));display:none}article.active{display:block}svg{display:block;width:100%}button{background:transparent;color:inherit;font:inherit;border:1px solid #739181;border-radius:5px;padding:6px 13px;cursor:pointer}button:focus-visible{outline:3px solid #e2bd76}button:disabled{opacity:.3;cursor:default}nav{height:58px;display:flex;align-items:center;justify-content:center;gap:13px}output{min-width:46px;text-align:center}aside{position:fixed;bottom:63px;left:50%;transform:translateX(-50%);width:min(750px,94vw);max-height:58vh;overflow:auto;background:#f6f4e9;color:#173c32;padding:18px 24px;border:2px solid #456959;box-shadow:0 4px 20px #0006;border-radius:6px}aside strong{font-size:17px}aside p{font-size:18px;line-height:1.45;margin:10px 0}aside button{float:right}[hidden]{display:none!important}@media print{@page{size:1280px 720px;margin:0}body{background:white}main{display:block;height:auto}article,article.active{display:block;width:100%;break-after:page}article:last-child{break-after:auto}nav,aside{display:none!important}}</style></head><body><main>SLIDES</main><nav aria-label="Controles de apresentação"><button id="back" aria-label="Slide anterior">←</button><output aria-live="polite"></output><button id="next" aria-label="Próximo slide">→</button><button id="toggle" aria-expanded="false" aria-controls="notes">Notas de fala</button></nav><aside id="notes" hidden><button id="close" aria-label="Fechar notas">×</button><strong>Notas de fala</strong>NOTES</aside><script>
const a=[...document.querySelectorAll('article')],p=[...document.querySelectorAll('[data-note]')],out=document.querySelector('output'),btn=document.getElementById('toggle'),notes=document.getElementById('notes');let n=0;
function show(i){n=Math.max(0,Math.min(a.length-1,i));a.forEach((e,j)=>e.classList.toggle('active',j===n));p.forEach((e,j)=>e.hidden=j!==n);out.textContent=(n+1)+' / 6';back.disabled=n===0;next.disabled=n===a.length-1;history.replaceState(null,'','#s'+(n+1))}
function openNotes(v){notes.hidden=!v;btn.setAttribute('aria-expanded',String(v))}
const back=document.getElementById('back'),next=document.getElementById('next');back.onclick=()=>show(n-1);next.onclick=()=>show(n+1);btn.onclick=()=>openNotes(notes.hidden);document.getElementById('close').onclick=()=>{openNotes(false);btn.focus()};document.addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey)return;if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(n+1)}else if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(n-1)}else if(e.key==='Home')show(0);else if(e.key==='End')show(a.length-1);else if(e.key.toLowerCase()==='n')openNotes(notes.hidden);else if(e.key==='Escape')openNotes(false)});show(/^#s[1-6]$/.test(location.hash)?Number(location.hash.slice(2))-1:0);
</script></body></html>'''.replace('SLIDES',markup).replace('NOTES',notesmarkup)
(R/'Board_Vitaliza.html').write_text(page)
