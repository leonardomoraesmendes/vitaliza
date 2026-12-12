"""Exploração dos assinantes antes do agrupamento. Exporta apenas agregados."""
from pathlib import Path
import json
import html
import numpy as np
import pandas as pd


def explorar(base, contexto, f, destino):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    linhas = []
    # Todas as candidatas numéricas são lidas; a chave nunca vira preditor.
    for origem, tabela in [("candidatas", base), ("dimensoes_com_exposicao", f)]:
        for col in tabela.select_dtypes(include="number"):
            s = tabela[col]
            q = s.quantile([.01, .25, .5, .75, .99])
            linhas.append(dict(origem=origem, variavel=col, pessoas=len(s), ausentes=int(s.isna().sum()),
                ausentes_pct=float(s.isna().mean()*100), zeros=int(s.eq(0).sum()), distintos=int(s.nunique()),
                minimo=float(s.min()), p01=float(q.loc[.01]), p25=float(q.loc[.25]), mediana=float(q.loc[.5]),
                p75=float(q.loc[.75]), p99=float(q.loc[.99]), maximo=float(s.max()), media=float(s.mean())))
    resumo = pd.DataFrame(linhas)
    resumo.to_csv(destino/'variaveis_antes_do_kmeans.csv', index=False)
    categorias = []
    for col in ['plano', 'canal_cobranca', 'nivel', 'dias_planejados_semana']:
        for categoria, n in contexto[col].astype('string').fillna('Não informado').value_counts().items():
            categorias.append(dict(variavel=col, categoria=categoria, pessoas=int(n), percentual=float(n/len(contexto)*100)))
    pd.DataFrame(categorias).to_csv(destino/'categorias_assinantes.csv', index=False)
    corr = base.drop(columns=['user_id']).select_dtypes(include='number').corr(method='spearman')
    corr.to_csv(destino/'correlacoes_candidatas.csv')
    correlacoes = []
    for i, a in enumerate(corr):
        for b in corr.columns[i+1:]:
            if abs(corr.loc[a,b]) >= .8:
                correlacoes.append(dict(variavel_a=a, variavel_b=b, spearman=float(corr.loc[a,b])))
    pd.DataFrame(correlacoes).to_csv(destino/'redundancias.csv', index=False)
    # Histogramas completos e auditáveis: caudas ficam na tabela, nunca são excluídas.
    graficos=[]
    for col in ['taxa_dias_ativos_90d','recencia_dias','proporcao_video_90d','tempo_assinatura_dias']:
        values=f[col].dropna().to_numpy()
        counts, edges=np.histogram(values,bins=12)
        barras=[]
        for i,n in enumerate(counts):
            h=float(n/max(counts)*130);x=40+i*38
            barras.append(f'<rect x="{x}" y="{165-h:.2f}" width="30" height="{h:.2f}" fill="#14684f"/>')
        graficos.append(f'<section><h2>{html.escape(col)}</h2><svg viewBox="0 0 520 205" role="img" aria-label="Histograma de {col}">'+''.join(barras)+f'<text x="40" y="190">{edges[0]:.2f}</text><text x="420" y="190">{edges[-1]:.2f}</text></svg><p>{len(values)} observados; {f[col].isna().sum()} ausentes. 12 intervalos de mesma largura.</p></section>')
    pagina='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Exploração antes do K-Means</title><style>body{font:17px/1.5 system-ui;max-width:1100px;margin:40px auto;padding:20px;color:#15382f}main{display:grid;grid-template-columns:1fr 1fr;gap:25px}section{border:1px solid #bacabc;padding:16px}h2{font-size:19px}svg{width:100%}text{font:14px Arial}</style><h1>Quem são os assinantes antes de agrupar?</h1><p>Pagantes no corte de 30/09/2026. Distribuições anteriores à imputação, ao log, ao corte de extremos e ao K-Means. Estatísticas completas em variaveis_antes_do_kmeans.csv.</p><main>'+''.join(graficos)+'</main><p>Frequência usa dias de cadastro disponíveis; recência ausente não significa zero; vídeo não comprova treino em casa. Dados agregados, sem nomes ou IDs.</p></html>'
    (destino/'Exploracao_visual.html').write_text(pagina,encoding='utf-8')
    result=dict(pessoas=len(base),sem_treino_90d=int(f.sem_treino_90d.sum()),sem_treino_2026=int(f.sem_treino_2026.sum()),
        tendencia_incompleta=int(f.tendencia_incompleta.sum()),exposicao_menor_90=int(f.exposicao_dias.lt(90).sum()),
        variaveis_lidas=int(len(resumo)),pares_redundantes=len(correlacoes))
    (destino/'exploracao_resumo.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    return result


def main():
    from clusterizacao_s5 import carregar, preparar, ROOT
    base, contexto = carregar()
    f, x, tratamentos = preparar(base, contexto)
    destino = ROOT / 'dados/saidas/s5_exploracao'
    resultado = explorar(base, contexto, f, destino)
    pd.DataFrame(tratamentos).to_csv(destino/'tratamentos.csv',index=False)
    x.corr(method='spearman').to_csv(destino/'correlacoes_apos_tratamento.csv')
    print(json.dumps(resultado,ensure_ascii=False,indent=2))
    return resultado


if __name__ == '__main__':
    main()
