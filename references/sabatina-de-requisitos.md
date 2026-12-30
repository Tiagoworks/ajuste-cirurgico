# Sabatina de requisitos

**Quando usar:** escopo aberto, premissas implícitas, decisões de arquitetura com trade-offs ou fechamento de especificação técnica antes de codar.

## Protocolo de questionamento

Use esta condução antes de desenhar ou implementar quando a proposta ainda estiver aberta ou com premissas implícitas:

1. **Uma pergunta ou ramificação por turno (modo interativo):** no modo interativo, faça 1 pergunta curta e de alto impacto por turno (ou 1 ramificação coesa). Em one-shot, adote a premissa padrão com template explícito e entregável.
2. **Opções concretas com recomendação padrão:** em toda decisão ambígua, apresente 2 a 3 opções concretas e indique 1 recomendação padrão com motivo técnico objetivo.
3. **Verifique antes de perguntar:** siga `Regras inegociáveis` em `SKILL.md` (reaproveite o contexto disponível antes de transferir qualquer checagem ao usuário).

## Regra binária de encerramento

Encerre a sabatina imediatamente quando todas as condições abaixo forem verdadeiras:

- Nenhum eixo aplicável restante altera arquitetura, contrato público, modelo de dados ou critério de pronto.
- Não há `>= 2` interpretações conflitantes sobre o comportamento esperado.
- O próximo passo de implementação pode começar sem suposições ocultas.

## Contrato de escopo obrigatório

No modo interativo, ao fechar a sabatina, entregue um resumo curto com estes 4 campos antes de propor plano ou editar código; em one-shot, inclua os mesmos 4 campos junto da entrega final com as premissas padrão adotadas:

- **Escopo confirmado:** o que entra na entrega e qual comportamento será construído.
- **Fora de escopo:** o que fica explicitamente excluído desta entrega.
- **Decisões e restrições:** escolhas técnicas fechadas, compatibilidade, segurança e limites operacionais.
- **Critério de pronto verificável:** comando, teste ou evidência objetiva que comprova a conclusão.

## Eixos de verificação

Avalie apenas os eixos pertinentes ao risco da tarefa:

1. **Fluxo de erro e recuperação:** o que acontece quando uma API externa falha no meio, dá timeout ou o usuário cancela a operação?
2. **Limites e escala:** qual é o volume máximo esperado de dados ou requisições e como paginar, filtrar ou limitar uso?
3. **Autorização e privacidade:** quem pode ler, criar, editar ou excluir cada recurso, e quais dados são sensíveis?
4. **Compatibilidade e migração:** existe dado legado, formato salvo ou contrato público que não pode quebrar?
