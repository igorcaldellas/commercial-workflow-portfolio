# Commercial Operations Lab

Uma consultoria B2B fictícia precisa conectar prospecção e gestão de oportunidades sem confundir volume de atividade com avanço comercial.

## Experiência

Abra `dist/operations-pt.html` pelo servidor local ou pela hospedagem estática. A versão inglesa é `operations.html`.

Uma base compartilhada contém seis empresas, doze contatos, seis oportunidades e eventos de abordagem, resposta, agendamento e realização. Os indicadores são derivados dos registros e respeitam o filtro de segmento. O valor de uma oportunidade é desconhecido, demonstrando o tratamento de nulos sem transformá-los em zero.

Experimente o Contato 9: responda, agende e marque a reunião como realizada. A cadência pausa na resposta e os indicadores acompanham a mudança. Repetir o mesmo evento não o duplica. Reiniciar restaura a referência.

Em Qualidade e passagem, complete os dados da primeira oportunidade e avance sua etapa. Problema declarado, responsável e próximo passo são requisitos. Datas vencidas e valores desconhecidos continuam visíveis como exceções, sem inventar evidência.

## Modelo e métricas

```mermaid
erDiagram
    COMPANY ||--o{ CONTACT : has
    COMPANY ||--o{ OPPORTUNITY : has
    CONTACT ||--o{ EVENT : generates
    CONTACT ||--o{ OPPORTUNITY : sponsors
```

| Entidade | Chave | Dados relevantes |
| --- | --- | --- |
| Empresa | id | nome, domínio reservado, segmento |
| Contato | id | empresa, e-mail fictício, papel, estado |
| Oportunidade | id | empresa, contato, etapa, valor, problema, responsável, próxima ação e data |
| Evento | id | contato, tipo, data, canal, evidência fictícia |

Referência inicial: 12 alcançados, 8 respostas, 6 pessoas com reunião agendada, 4 com reunião realizada. Quatro oportunidades abertas somam USD 108.000 conhecidos, com um valor desconhecido adicional. Uma ganha de USD 60.000 e uma perdida produzem win rate de 50%. Valor contratado não é receita recebida ou reconhecida. São premissas didáticas, não resultados profissionais.

## HubSpot pessoal

`examples/hubspot/` contém arquivos reproduzíveis para empresas, contatos e negócios, gerados pelo mesmo modelo do site. Os botões da demo exportam o estado atual do navegador; os arquivos do repositório representam a referência inicial.

1. Use somente a conta pessoal de demonstração. Não importe dados comerciais reais.
2. Importe empresas por domínio e contatos por e-mail; associe-os pelo domínio conforme os campos oferecidos pelo importador.
3. Antes dos negócios, confira o pipeline e mapeie as etapas: discovery → Appointment scheduled; technical → Qualified to buy; proposal → Presentation scheduled; won → Closed won; lost → Closed lost. Este mapeamento para etapas padrão é demonstrativo, não uma equivalência universal.
4. Na importação de múltiplos objetos, associe negócios por e-mail do contato e domínio da empresa. Guarde os IDs do CRM após a primeira importação; reimportar negócios por nome pode duplicá-los.
5. Valide os totais e associações na interface. Datas de criação do CRM são datas da importação, não as datas dos eventos fictícios.

O site não acessa o HubSpot nem simula uma integração ao vivo. Não incorpora tokens. Relatórios avançados, automações e objetos personalizados só devem ser configurados quando disponíveis no plano. Eventos históricos e regras são demonstrados no site, não importados por esses três CSVs.

## Decisões de implementação

- Scripts determinísticos calculam e validam; nenhuma chamada paga de IA.
- IA pode auxiliar preparação e revisão, mas não decide avanço nem envia comunicação.
- Estado e histórico são entidades distintas; correções de campos não apagam eventos.
- Estado da simulação fica no armazenamento local do navegador. Não há backend, autenticação ou envio externo.
- As demonstrações anteriores permanecem disponíveis como cenários separados; os novos números pertencem exclusivamente ao laboratório integrado.
- Testes verificam idempotência, critérios de avanço, soma por segmento e denominadores vazios.

## Evolução futura

Sincronização autenticada exige serviço privado, mapa de IDs, logs de resultados e controle de duplicação. O código público deve conter somente o contrato e dados fictícios. Esta versão não afirma que esses componentes já foram implantados.
