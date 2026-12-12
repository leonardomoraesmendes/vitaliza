"""Exporta somente evidências agregadas e documentos da proposta S10."""
from pathlib import Path
import html
import json
import re
import shutil
from xml.sax.saxutils import escape
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'saidas/s10'
ANEXOS=OUT/'anexos'
VERDE=colors.HexColor('#14684f')
for name,file in [('Vera','Vera.ttf'),('VeraBold','VeraBd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path(reportlab.__file__).parent/'fonts'/file)))
pdfmetrics.registerFontFamily('Vera',normal='Vera',bold='VeraBold',italic='Vera',boldItalic='VeraBold')
styles=getSampleStyleSheet()
for name in ['Normal','BodyText','Heading1','Heading2','Title']:
    styles[name].fontName='Vera';styles[name].textColor=colors.HexColor('#15382f')
styles['BodyText'].fontSize=9.5;styles['BodyText'].leading=14
styles['Heading1'].fontSize=18;styles['Heading1'].leading=24
styles['Heading2'].fontSize=12;styles['Heading2'].leading=17
styles.add(ParagraphStyle(name='Cell',fontName='Vera',fontSize=7.4,leading=10,textColor=colors.HexColor('#15382f')))

def p(s,style='BodyText'):
    s=escape(s)
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=s.replace('`','')
    return Paragraph(s,styles[style])

def markdown_pdf(text,path):
    story=[]; lines=text.splitlines();i=0
    while i<len(lines):
        s=lines[i].strip();i+=1
        if not s:continue
        if s=='<!-- pagebreak -->':story.append(PageBreak());continue
        if s.startswith('|'):
            rows=[s]
            while i<len(lines) and lines[i].strip().startswith('|'):
                rows.append(lines[i].strip());i+=1
            rows=[r for r in rows if not re.fullmatch(r'[| :\-]+',r)]
            data=[[p(c.strip(),'Cell') for c in r.strip('|').split('|')] for r in rows]
            if not data:continue
            n=len(data[0]); widths=[(A4[0]-84)/n]*n
            t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e1eee3')),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#b6c9bc')),('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
            story.extend([t,Spacer(1,10)]);continue
        if s.startswith('# '):story.append(p(s[2:],'Heading1'))
        elif s.startswith('## '):story.append(p(s[3:],'Heading2'))
        else:story.append(p(s.lstrip('- ')))
    def footer(c,doc):
        c.setFont('Vera',7);c.setFillColor(VERDE)
        c.drawString(42,25,'Vitaliza | Case V1 | Proposta para revisão conjunta')
        c.drawRightString(A4[0]-42,25,str(doc.page))
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=42,leftMargin=42,topMargin=35,bottomMargin=42,title=path.stem,author='John; preparação assistida por Codex; revisão humana pendente').build(story,onFirstPage=footer,onLaterPages=footer)

def line_chart(frame,column,title,path):
    vals=frame[column].astype(float);lo,hi=float(vals.min()),float(vals.max());span=hi-lo or 1
    xs=[65+i*75 for i in range(len(vals))];ys=[235-(v-lo)/span*160 for v in vals]
    body=[f'<text x="45" y="35" font-size="19">{escape(title)}</text>', '<path d="M65 65V235H535" fill="none" stroke="#839b8d"/>']
    body.append('<polyline points="'+' '.join(f'{x},{y:.2f}' for x,y in zip(xs,ys))+'" fill="none" stroke="#14684f" stroke-width="3"/>')
    for x,y,k,v in zip(xs,ys,frame.k,vals):
        body.extend([f'<circle cx="{x}" cy="{y:.2f}" r="4" fill="#14684f"/>',f'<text x="{x}" y="257" text-anchor="middle">k={k}</text>',f'<text x="{x}" y="{y-12:.2f}" text-anchor="middle">{v:.3f}</text>'])
    path.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 610 285" role="img" aria-label="'+escape(title)+'"><rect width="610" height="285" fill="#faf9f0"/><g fill="#15382f" font-family="Arial,sans-serif" font-size="12">'+''.join(body)+'</g></svg>')

def main():
    ANEXOS.mkdir(parents=True,exist_ok=True);dest=ANEXOS/'exploracao';dest.mkdir(exist_ok=True)
    for source in (ROOT/'dados/saidas/s5_exploracao').iterdir():
        if source.suffix in ('.csv','.json','.html'):shutil.copy2(source,dest/source.name)
    for name in ['perfil_segmentos.csv','varredura_k.csv','centros_padronizados.csv','resumo.json','ponte_linhas.csv']:
        shutil.copy2(ROOT/'dados/saidas/s5_leo'/name,dest/name)
    perfis=pd.read_csv(dest/'perfil_segmentos.csv')
    perfis.insert(1,'persona',perfis.segmento.map({0:'Adormecidos',1:'Rotina em casa',2:'Rua e ritmo',3:'Novatos'}))
    perfis.to_csv(dest/'personas_comportamento.csv',index=False)
    k=pd.read_csv(dest/'varredura_k.csv')
    line_chart(k,'inercia','Inércia por número de grupos',dest/'cotovelo.svg')
    line_chart(k,'silhueta','Silhueta por número de grupos',dest/'silhueta.svg')
    z=pd.read_csv(dest/'centros_padronizados.csv',index_col=0)
    cells=[]
    for i,(segment,row) in enumerate(z.iterrows()):
        cells.append(f'<text x="14" y="{85+i*45}">Grupo {segment}</text>')
        for j,(name,value) in enumerate(row.items()):
            shade='#b2d9c2' if value>=0 else '#edcf9f'
            cells.append(f'<rect x="{115+j*105}" y="{60+i*45}" width="102" height="38" fill="{shade}"/><text x="{165+j*105}" y="{85+i*45}" text-anchor="middle">{value:.2f}</text>')
    legend=''.join(f'<text x="15" y="{300+j*23}">{j+1}. {escape(name)}</text>' for j,name in enumerate(z.columns))
    header=''.join(f'<text x="{165+j*105}" y="45" text-anchor="middle">{j+1}</text>' for j in range(len(z.columns)))
    (dest/'centros.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 500" role="img" aria-label="Centros nas oito dimensões padronizadas"><rect width="980" height="500" fill="#faf9f0"/><g font-family="Arial,sans-serif" font-size="16" fill="#15382f">'+header+''.join(cells)+legend+'</g></svg>')
    r=json.loads((ROOT/'dados/saidas/s10/resultados.json').read_text());(ANEXOS/'resultados_agregados.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    method='''# Método e evidências — Vitaliza V1

Proposta para revisão conjunta, 10/12/2026. Referência: main oficial 24bb9f6. O case V1 foi confirmado por John; não há troca de referência pendente.

## 1. Explorar antes de agrupar

Preparação oficial preservada: exclusão de contas de teste, reconstrução do histórico, normalização de fusos e deduplicação. Os 9.383 treinos duplicados são tratados pela regra existente. Nenhum arquivo bruto foi alterado.

As tabelas de exploração descrevem candidatas e oito dimensões com ausências, zeros, percentis, caudas e correlações. Frequência e posts consideram exposição ao cadastro; ausência de treino não vira automaticamente erro. Há 759 sem treino em 90 dias, 177 sem treino observado em 2026 e 1.938 com tendência incompleta. A taxa de dias ativos é dividida por min(90, dias desde cadastro + 1).

Fontes: notebook 08; src/exploracao_assinantes_s5.py; anexos/exploracao/variaveis_antes_do_kmeans.csv, categorias_assinantes.csv, redundancias.csv e tratamentos.csv. Histogramas completos em Exploracao_visual.html.

## 2. Pessoas e limites dos segmentos

| Segmento histórico | Pessoas | Comportamento observado | Limite de interpretação |
|---|---|---|---|
| Adormecidos | 2.783 | Mediana de 2 dias ativos/90 e 36,75 dias de recência | Pouco uso não prova rejeição ao contato |
| Rotina em casa | 4.315 | 24 dias ativos/90 e 85,7% de vídeo | Vídeo não demonstra localização |
| Rua e ritmo | 4.793 | 26 dias ativos/90 e 19,2% de vídeo | Nome não prova motivação |
| Novatos | 2.862 | 38 dias de assinatura e 32,4% de frequência relativa | 492 já têm ao menos 90 dias |

K-Means de Leonardo mantido: oito dimensões, imputação registrada, log, corte p1/p99 e padronização. k=4 combina estabilidade (ARI médio 0,990) e tamanho dos grupos; não maximiza a silhueta. Silhueta 0,169 indica separação fraca. Ward na amostra de 6.000 tem ARI 0,630 contra K-Means: há concordância parcial, não validação de uma verdade única. Nomes e subdivisões precisam de deliberação real.

Fontes: src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, varredura_k.csv, centros_padronizados.csv e resumo.json. Gráficos: cotovelo.svg, silhueta.svg e centros.svg.

## 3. Saída como desdobramento

Em setembro, 714 dos 14.319 pagantes iniciais expiraram (4,99%); isso difere de renovação desligada e do churn médio de referência. Última cobrança aprovada anterior à expiração, líquida e mensalizada, soma R$20.797,77: valor associado, não receita futura perdida garantida.

A regressão usa sete cortes de março/2025 a março/2026 (84.633 observações pessoa-corte), validação maio/2026 e teste agosto/2026. Entradas: mensal, loja, log de tempo do vínculo, log de atividades do mês anterior e proximidade do aniversário anual (proxy). Mesma pessoa pode aparecer em mais de um corte; não tratar as linhas como clientes independentes.

O desfecho é expiração em 60 dias; o threshold herdado é o percentil 80 da validação (20,667%). No teste: 14.032 pessoas, 1.469 saídas, 3.112 alertas e 971 acertos; precisão 31,20%, recall 66,10% e AUC 0,8718. Isso mede previsão, não resposta ao contato. Calibração, custo dos erros e deterioração temporal exigem revisão antes de uso operacional.

Fonte executável: src/analise_s10.py; notebook 09; anexos/resultados_agregados.json.

## 4. Intervenção e economia condicionais

Campanha de agosto: denominador mantém todos os 14.120 alocados. Expirações em 30 dias a partir de 10/08/2026 10h. Controle 195/3.579 (5,45%); desafio 181/3.515 (5,15%). Ganho absoluto 0,299 p.p., intervalo de Wald 95% [-0,743; 1,342] p.p. Intervalos exploratórios sem ajuste por múltiplas comparações. Conferir a alocação original e possíveis diferenças de exposição. A ausência de efeito sobre o uso não foi demonstrada.

Coorte demonstrativa: Novatos com score acima do threshold, 736 elegíveis, 75 com ao menos 90 dias. Sorteio reproduzível 368/368, sem envio. Esse público, o threshold e a oferta continuam propostas. Não presumir que todo elegível está em onboarding.

Hipóteses do ROI: R$400 de preparação, R$0,01 de e-mail e R$0,02 de IA por tratado; contribuição média R$31,3047/mês; três meses adicionais. Custo R$411,04. Aplicar o efeito geral de agosto resulta em saldo central de -R$307,67 e ROI -74,85%; equilíbrio em 1,189 p.p. O intervalo transportado é sensibilidade, não previsão desta coorte. Tecnologia completa, transporte do efeito e horizonte não estão validados. Planilha ROI preservada da revisão local e sujeita a revisão humana.

Fontes: anexos/ROI_Vitaliza.xlsx; notebook 09. CAC V1 R$118 e teto CRM R$40 mil/mês não são custos medidos deste piloto.

## 5. Decisões e revisão humana

Anexos A/B distinguem operação técnica, evidência automatizada e aceite humano. Este PR não produz commits dos colegas nem registra conferência humana inexistente. A sugestão de revisar juntos no sábado ainda não comprova reunião ou decisões realizadas.

Permanecem: nomes/subdivisões, interpretação final, público, threshold, oferta, custos, causas de divergências de chargeback/cadastro/preço e impacto da campanha no uso. Se for preciso confirmar um requisito de avaliação com o professor, registrar pergunta e resposta reais. Ver docs/entregas/revisao_conjunta_s10.md e conferencia_sugestoes_kiril_s10.md.
'''
    (ANEXOS/'Metodo_e_evidencias.md').write_text(method)
    markdown_pdf(method,ANEXOS/'Metodo_e_evidencias.pdf')
    executivo='''# Vitaliza — executivo para revisão

Case V1 | 10/12/2026 | Proposta sujeita a revisão do grupo

## Conhecer os assinantes vem primeiro

Os 14.753 pagantes no corte de 30/09/2026 apresentam quatro padrões de uso. A segmentação combina frequência, intensidade, recência, tendência, modalidade, atividade social e tempo de assinatura. Os grupos apoiam hipóteses de serviço; não demonstram motivos pessoais.

| Padrão observado | Pessoas | Evidência central |
|---|---|---|
| Baixa atividade | 2.783 (18,9%) | Mediana de 2 dias ativos em 90 e recência de 36,75 dias |
| Predomínio de vídeo | 4.315 (29,2%) | 24 dias ativos/90 e 85,7% de vídeo |
| Predomínio ao ar livre | 4.793 (32,5%) | 26 dias ativos/90 e 19,2% de vídeo |
| Menor tempo de assinatura | 2.862 (19,4%) | 38 dias de assinatura e frequência relativa de 32,4% |

Esses rótulos descritivos são propostos; as chaves históricas são preservadas. Vídeo não prova treino em casa; a persona Novatos inclui 492 pessoas com pelo menos 90 dias. As necessidades de cada grupo devem ser discutidas, sem presumir que pouco uso identifica quem será prejudicado pelo contato.

## O que a exploração acrescentou

A preparação já tratava problemas reais, incluindo 9.383 treinos duplicados. O complemento mostra distribuição, ausências, extremos e relações entre variáveis antes do agrupamento. Frequência é ajustada à janela de cadastro. Há 759 pessoas sem treino em 90 dias e 1.938 com janela insuficiente para comparar tendência.

Os grupos são estáveis nas reamostras (ARI médio 0,990), mas pouco separados (silhueta 0,169). A concordância parcial com Ward (ARI 0,630) reforça que se trata de uma leitura exploratória de comportamentos contínuos. O número de grupos não deve ser defendido apenas por uma métrica.

Fontes: notebook 08; src/clusterizacao_s5.py; anexos/exploracao/personas_comportamento.csv, exploracao_resumo.json, varredura_k.csv e resumo.json.

<!-- pagebreak -->

# Retenção: decisão ainda condicional

## Prever saída não mede efeito de contato

Em setembro, 714 dos 14.319 pagantes iniciais expiraram: churn de 4,99% no mês. As últimas cobranças líquidas mensalizadas associadas somam R$20,8 mil, sem equivaler a perda futura garantida. Renovação desligada é outro indicador.

O modelo temporal identifica expiração em 60 dias. No teste de agosto, precisão de 31,2%, recall de 66,1% e AUC de 0,872. O threshold de 20,67% vem do percentil 80 da validação; custo dos erros e escolha operacional ainda precisam de debate.

## O piloto precisa justificar público e investimento

O recorte demonstrativo reúne 736 pessoas da persona Novatos, incluindo 75 com pelo menos 90 dias de assinatura. A divisão 368/368 é simulação e nenhum contato foi enviado. Se o objetivo for onboarding, o filtro precisa ser revisto e as contas refeitas.

Na campanha de agosto, desafio teve 5,15% de expirações contra 5,45% no controle em 30 dias: diferença de 0,299 p.p., intervalo exploratório de -0,743 a 1,342 p.p. A incerteza inclui dano. O efeito sobre uso e seu transporte para a nova coorte não foram demonstrados.

Com as hipóteses herdadas de R$411,04 de custo e três meses adicionais de contribuição, o saldo central é -R$307,67; o equilíbrio exige 1,189 p.p. de ganho. Esse custo não cobre toda a tecnologia. A escolha de testar para aprender, apesar do saldo central negativo, exigiria decisão explícita do grupo.

## O que levar à discussão conjunta

Validar os nomes e necessidades dos segmentos; decidir público, caminho, threshold, oferta e custos; conferir os números no código e na planilha; registrar a revisão humana e as decisões reais nos anexos A/B e nos comentários do PR. A proposta de sábado permite revisar a narrativa inteira, mas não é apresentada como reunião já realizada.

Fontes: notebook 09; src/analise_s10.py; anexos/resultados_agregados.json; anexos/ROI_Vitaliza.xlsx. Pendências detalhadas em docs/entregas/revisao_conjunta_s10.md e conferencia_sugestoes_kiril_s10.md.
'''
    (OUT/'Executivo_Vitaliza.md').write_text(executivo)
    markdown_pdf(executivo,OUT/'Executivo_Vitaliza.pdf')
    for name in ['anexo_a_decisoes_s10','anexo_b_ia_s10']:
        markdown_pdf((ROOT/'docs/entregas'/f'{name}.md').read_text(),ANEXOS/f'{name}.pdf')
    print('Exportados executivo, método, anexos e exploração agregada, sem registros individuais.')

if __name__=='__main__':main()
