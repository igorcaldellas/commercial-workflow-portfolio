# Roteiro de prática — inteligência comercial

Este projeto usa apenas dados fictícios. Não é necessário conectar uma conta de CRM, comprar créditos ou enviar mensagens.

## Primeira sessão: Python e qualidade dos dados

Na raiz do repositório, execute `python projects/commercial-intelligence/pipeline.py`.

Abra `output/metrics.json`: explique de onde vieram 50 oportunidades, 8 ganhas e 6 perdidas. Depois abra `pipeline.py` e localize as funções `load_source`, `clean_events` e `transform`.

1. Rode novamente e compare `manifest.json`. Os hashes devem ser iguais: a rotina não acumula registros.
2. Leia `quality.json`. Por que um evento foi rejeitado como duplicado e outro por não ter contato?
3. Mude a regra de respostas simuladas e ajuste o teste correspondente, sem alterar a fórmula de resposta para esconder a mudança.
4. Abra o SQLite local com uma ferramenta gratuita de sua preferência e confira:

```sql
SELECT outcome, COUNT(*) AS opportunities, SUM(amount) AS amount
FROM Deals
GROUP BY outcome;
```

Você deve conseguir explicar: listas e dicionários, validação, datas, CSV, funções, exceções, consulta SQL, chaves, teste e repetibilidade. A implementação usa a biblioteca padrão; **não afirmar experiência com pandas por causa deste projeto**.

## Segunda sessão: n8n

Com o n8n Community instalado localmente no mesmo computador:

1. Inicie `python projects/commercial-intelligence/local_api.py`.
2. Importe `n8n/commercial-intelligence.json`.
3. Execute manualmente e examine entrada/saída dos três nós.
4. Pare o Python e execute de novo. Identifique a falha da chamada HTTP e o limite de tentativas.
5. Reinicie o Python e execute novamente. Confirme que os totais não dobram.

Você deve conseguir explicar: gatilho manual, requisição HTTP, JSON, fluxo de dados, erro, tentativa limitada e idempotência. O n8n não publica ou atualiza o Power BI automaticamente nesta versão.

## Terceira sessão: Power BI

Com o Power BI Desktop instalado, abra `powerbi/CommercialIntelligence.pbip` e atualize o modelo.

1. Em Transformar dados, veja a promoção dos cabeçalhos, a conversão de campos vazios em nulos e a tipagem explícita.
2. Inspecione as sete tabelas e os seis relacionamentos. Explique o lado um, o lado muitos e a direção do filtro.
3. Leia a medida `Win Rate`. Por que oportunidades abertas ficam fora do denominador?
4. Crie um segmentador por `Companies[segment]` e confira os mesmos totais na prévia HTML.
5. Crie uma medida com `DIVIDE` para a proporção de reuniões realizadas. Explique por que não corresponde necessariamente à taxa histórica de comparecimento de uma coorte real.

Você deve conseguir explicar: Power Query, modelo de dados, contexto de filtro, DAX, medidas, segmentação, qualidade e limites dos indicadores. O projeto foi aberto e atualizado no Desktop em 07/12/2026, com três páginas e 15 visuais conferidos. A seleção do canal Email retornou 40 alcançados e 20 respostas; os totais coincidiram com o Python. A validação de JSON continua sendo uma checagem complementar, pois não executa DAX ou M.

## Como demonstrar em uma entrevista

Comece pelo problema, apresente o fluxo, execute uma transformação e explique uma exceção. Mostre o código e um teste. Diferencie claramente a sua prática pessoal deste cenário demonstrativo de resultados de clientes. Atualize o currículo somente com as atividades que você conseguir explicar e reproduzir.

## Ganho operacional a medir depois

Esta primeira versão não altera a operação comercial real. Um futuro piloto somente de leitura pode comparar tempo de preparação do fechamento, quantidade de intervenções manuais e chamadas de IA necessárias. O tempo do script não mede créditos do plano. Não há economia percentual comprovada ainda.
