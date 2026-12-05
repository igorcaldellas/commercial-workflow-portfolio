# Base de demonstração para portfólio de relatórios

Cenário inteiramente sintético importado no HubSpot pessoal em 05/12/2026. Nenhum dado de cliente, mensagem real ou credencial. Não representa desempenho profissional real.

## Universo

30 empresas, 120 contatos e 50 oportunidades: 200 registros. Os registros de exemplo originalmente fornecidos pelo HubSpot permanecem fora desse universo.

| Etapa padrão do HubSpot | Quantidade |
| --- | ---: |
| Appointment Scheduled | 10 |
| Qualified To Buy | 8 |
| Presentation Scheduled | 8 |
| Decision Maker Bought-In | 6 |
| Contract Sent | 4 |
| Closed Won | 8 |
| Closed Lost | 6 |

São 36 oportunidades abertas e 14 encerradas. Win rate de referência = 8 / 14 = 57,14%. A distribuição atual por etapa não comprova conversão histórica entre etapas.

## Arquivos e operação

- `scenario.json`: cenário completo e ligações por IDs fictícios.
- `contacts-companies.csv`: contatos, associações e atributos empresariais. Empresas são identificadas pelo domínio e contatos pelo e-mail reservado de exemplo.
- `companies.csv`: atributos empresariais de referência.
- `new-deals.csv`: somente as 44 oportunidades adicionais. As seis iniciais já existiam. **Não reimportar este arquivo como criação:** negócios exigem o ID real do CRM para futuras atualizações sem duplicar.

Na importação, mapear Industry, Number of Employees e Annual Revenue para **Company properties**; Lifecycle Stage e Lead Status para **Contact properties**; Close Date, Amount e demais atributos comerciais para **Deal properties**. Datas em year-month-day, fuso America/Sao_Paulo.

As importações foram conferidas sem erros: 132 novos registros e 18 atualizados na expansão de contatos/empresas; depois 44 novos negócios. Os 24 registros sintéticos anteriores foram reaproveitados. Não foram importados eventos históricos nem executadas comunicações.

## Relatórios que esta base permite construir

| Pergunta de negócio | Visualização | Definição e limite |
| --- | --- | --- |
| Onde o pipeline está concentrado? | Quantidade e valor por etapa | Contar negócios únicos; mostrar valores ausentes separadamente |
| Qual é o volume de contratos ganhos? | Valor e quantidade de ganhos por mês de fechamento | Valor contratado é diferente de receita recebida |
| Como estão os fechamentos? | Ganhas versus perdidas | Win rate usa apenas encerrados; não incluir abertos no denominador |
| Como varia o ticket? | Ticket médio por etapa | Excluir valor desconhecido; não substituir por zero |
| Qual é o perfil das contas? | Empresas por setor e porte | Contar empresas únicas, sem multiplicar pela quantidade de contatos |
| Como se distribui a qualificação? | Contatos por Lifecycle Stage | Estado atual; não equivale à trajetória histórica |
| O que afeta a confiabilidade do forecast? | Negócios abertos sem valor e sem responsável | Distinguir ausência de informação e zero |

Os valores comerciais do cenário são premissas em USD; conferir a moeda configurada na conta antes de publicar um relatório. Fechamentos anteriores à importação são datas fictícias para análise didática. A data de criação no HubSpot é a data real da importação, não uma simulação retroativa de geração de leads. Os seis negócios iniciais conservaram as datas atribuídas pelo CRM; `scenario.json` documenta a referência didática.

Esta base ampliada é independente do laboratório interativo de 12 contatos. Não há sincronização automática do HubSpot com o site. Um futuro painel público deve usar exportação revisada e indicar a data do snapshot.
