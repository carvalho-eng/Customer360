# Customer360 | Quem volta a comprar?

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
