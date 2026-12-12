# Customer360 2.0 · Análise e previsão de recompra

[Baixar painel interativo](https://github.com/carvalho-eng/Customer360/raw/refs/heads/main/Customer360.html) · [Notebook](Customer360.ipynb) · [Modelo em Python](gerar.py) · [Validação por quintil](resultados/validacao.csv)

Salve o arquivo **Customer360.html** e abra no navegador. Funciona offline, sem instalação.

**O modelo consegue ordenar clientes pela chance de voltar?** No teste com 2.772 clientes, 90,1% do grupo de maior propensão voltaram em 90 dias, contra 37,8% no grupo de menor propensão. A ROC AUC foi 0,730. O modelo subestimou as taxas em todos os quintis, por isso é mais útil para priorizar testes do que para projetar vendas.

## Explore o painel

- **Visão geral e Clientes** — filtre por período e mercado, examine a curva de Pareto e exporte o ranking RFM em CSV.
- **Retenção e Mapa** — compare coortes e explore a distribuição das vendas.
- **Previsão e Campanhas** — consulte estimativas individuais e simule o ponto de equilíbrio de uma campanha.

 O arquivo contém dados agregados por pedido com identificadores substituídos, geografia, gráficos e estimativas. O notebook original documenta a análise descritiva. O gerador em Python acrescenta aprendizado de máquina e prepara o HTML interativo.

![Visão geral](resultados/capa.png)

## Reproduzir a versão 2.0

Com Python 3.12, execute na pasta extraída, em ambiente virtual:

```sh
python -m pip install -r requirements.txt
python gerar.py
```

Na primeira execução, o gerador baixa o ZIP da UCI em dados e verifica seu SHA-256. Depois usa esse arquivo, o mapa Natural Earth (1:110m) em assets/mundo.json e o modelo visual em assets/painel.html. A instalação requer conexão. O HTML pronto funciona sem servidor e não consulta serviços externos. A pasta resultados contém imagens e tabelas descritivas, métricas e validação por quintil. A capa é uma captura estática.

## Modelo de propensão em 90 dias

- Cada observação é um cliente com compra nos 180 dias anteriores ao corte. A variável alvo vale 1 quando há um pedido válido no intervalo de 90 dias a partir do corte. Clientes podem reaparecer em datas diferentes. O identificador não entra no modelo.
- Atributos calculados antes do corte: pedidos, valor bruto, dias distintos de compra, dias desde a última compra e tempo desde a primeira compra na janela. Transformação log1p, padronização e regressão logística. O ajuste das transformações usa só o treino.
- Treino em 01/06/2011 (2.659 clientes), teste posterior em 01/09/2011 (2.772). Os períodos dos alvos não se sobrepõem. No teste, 60,71% compraram novamente. Isso mede clientes ativos na janela, enquanto a taxa de 45,49% da análise descritiva acompanha a primeira compra observada.
- ROC AUC 0,730. Brier 0,212, contra 0,250 usando a taxa do treino para todos. No quintil inferior, previsão média de 25,1% e taxa observada de 37,8%. No superior, 87,1% e 90,1%. Empates são divididos pela ordem do código. O modelo ordenou os grupos, mas subestimou a taxa nos cinco. Uma única janela de teste pode sofrer efeitos sazonais. Antes de uso operacional, testar outros cortes e recalibrar.
- Após a avaliação, novo ajuste com os dois cortes para estimar a propensão em 10/12/2011 de 3.477 clientes. Sem resultados futuros disponíveis para esse corte. O simulador usa premissas manuais e não infere efeito causal das probabilidades.

## Escopo dos filtros

Visão geral e Clientes recalculam o RFM no recorte. Retenção usa a primeira compra observada no mercado e acompanha a coorte além do intervalo de entrada. Mapa destaca o mercado selecionado, com pontos aproximados e rótulos sem geografia apenas na tabela. Previsão e Campanhas usam a base completa na última data, independentemente dos filtros.

A simulação padrão considera 80 recorrentes inativos de alto valor, 100% de alcance, 5 pontos percentuais de aumento, ticket de £100, margem de 30%, £0,50 por contato e £40 fixos. O saldo hipotético é de £40, com ROI de 50%. Se o ganho for zero, o saldo cai para −£80.

Cartografia: [Natural Earth](https://www.naturalearthdata.com/), domínio público. Gráficos: Plotly.js, licença MIT. A base original é redistribuída com atribuição no final deste documento.

---

## Análise descritiva | Quem volta a comprar?

**Paulo Carvalho** · Python · pandas · NumPy · Matplotlib · Seaborn

[Ver análise e gráficos](Customer360.ipynb) · [Abrir no Google Colab](https://colab.research.google.com/github/carvalho-eng/Customer360/blob/main/Customer360.ipynb)

Uma loja on-line britânica quer decidir a quem oferecer um incentivo de retorno. A análise separa duas oportunidades comerciais — estimular uma segunda compra e recuperar clientes recorrentes que deixaram de comprar.

## Resultados

| Indicador | Resultado |
| --- | ---: |
| Clientes identificados com compras válidas | 4.338 |
| Pedidos (pares distintos de cliente e fatura) | 18.532 |
| Ticket médio / mediano | £ 480,87 / £ 303,04 |
| Recompra em 90 dias | 45,49% |
| Retenção no mês seguinte, ponderada por tamanho da coorte | 23,65% |

**1.533 de 3.370 clientes elegíveis** voltaram em outro dia dentro de 90 dias. Os outros 968 clientes da base não tiveram 90 dias completos de acompanhamento e ficaram fora do cálculo. A retenção mensal usa outra janela — o mês de calendário seguinte ao da primeira compra observada.

Os 864 clientes ativos de alto valor responderam por **68,25% do valor bruto**. Como o gasto é um dos critérios do segmento, essa concentração não demonstra por si só o efeito de uma campanha.

## Decisão comercial

Entre 602 compradores recorrentes sem compras há mais de 90 dias, **80 estavam no quartil superior de gasto**. Minha recomendação é testar a reativação desse grupo com um controle aleatório e acompanhar a receita incremental por cliente em 30 dias. O grupo é pequeno, então os resultados iniciais devem ser tratados como exploratórios.

Para clientes de primeira compra, testaria um lembrete com produtos complementares. O indicador seria a diferença na recompra em 90 dias entre quem recebeu a mensagem e o grupo de controle.

## Método e limites

- Das 541.909 linhas, foram excluídas em sequência 135.080 sem cliente, 8.905 de cancelamento e 40 com quantidade ou preço não positivo. Restaram 397.884 linhas.
- Mantive linhas idênticas porque a base não possui uma chave individual de item. Removê-las reduziria o total bruto em £ 24.199,01.
- RFM combina dias desde a última compra, número de pedidos e valor bruto. A data de referência é 10/12/2011. Os cortes de inatividade são hipóteses comerciais. Ausência de compra não comprova abandono.
- As coortes usam a primeira compra observada. Dezembro de 2011 é parcial e foi excluído da matriz mensal. O histórico inclui atacadistas e os valores positivos não descontam devoluções posteriores.

## Como reproduzir

Abra o notebook no Colab e execute todas as células em ordem. O notebook baixa o arquivo da UCI quando não encontra a cópia local e gera as tabelas e gráficos na pasta `resultados`. Para execução local, use Jupyter com pandas, NumPy, openpyxl, Matplotlib e Seaborn.

## Fonte

Chen, D. (2015). [Online Retail](https://doi.org/10.24432/C5BW33). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Transações de 01/12/2010 a 09/12/2011. Limpeza, agregações e visualizações realizadas neste projeto.

[Paulo Carvalho no LinkedIn](https://www.linkedin.com/in/paulo-carvalho-3a77a5300/) · [Outros projetos](https://github.com/carvalho-eng)

