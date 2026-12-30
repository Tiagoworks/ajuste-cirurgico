# Disciplina de código cirúrgico

**Quando usar:** correção de bugs, refatoração de código legado, remoção de débito técnico, revisão de diff/PR ou prevenção de complexidade excessiva (over-engineering).

## As quatro regras operacionais

1. **Pensar antes de codar:** explicite premissas, incertezas e alternativas antes de editar arquivos, seguindo o critério de parada/one-shot definido em `SKILL.md` (`Critérios binários de roteamento e parada`).
2. **Simplicidade primeiro:** escreva o código mínimo que resolve o problema real. Evite criar abstrações, fábricas ou extensibilidade especulativa para casos futuros que ninguém pediu.
3. **Mudanças cirúrgicas:** altere apenas as linhas diretamente exigidas pela tarefa. Preserve o estilo local, contratos públicos e código adjacente que já funciona.
4. **Execução orientada a metas verificáveis:** transforme pedidos amplos ("melhore X", "estabilize Y") em critérios objetivos e testáveis, executando o ciclo até todos passarem.

## Depuração sistemática em 4 fases

Antes de aplicar qualquer correção, siga esta sequência sem pular etapas:

1. **Investigação de causa raiz:** leia o stack trace inteiro do início ao fim, crie uma reprodução mínima e consistente do erro e instrumente as fronteiras de entrada e saída em sistemas multicamada. Rastreie o dado inválido de trás para frente até o ponto exato de origem e use `git bisect` quando o bug for regressão entre commits.
2. **Análise de padrão:** compare o trecho com defeito contra um fluxo equivalente que já funciona no próprio repositório para isolar diferenças de contrato, estado ou ordem de execução.
3. **Hipótese única e teste mínimo:** formule uma hipótese objetiva por vez e altere apenas 1 variável ou condição antes de rodar a reprodução novamente; evite empilhar várias tentativas cegas no mesmo teste.
4. **Teste de regressão obrigatório:** escreva um teste automatizado que falha antes da correção pelo motivo exato do bug e passa depois da correção, impedindo retorno silencioso.

## Checklist binário pré-entrega

- **Escopo do diff:** rode `git diff --stat` e revise cada hunk; 100% das linhas alteradas correspondem ao pedido atual.
- **Limpeza proporcional:** remova código morto, imports ou variáveis criados pela mudança, preservando blocos alheios e símbolos fora do escopo.
- **Limite de simplicidade:** se um requisito simples passar de 200 linhas alteradas ou 3 novas abstrações/arquivos, simplifique antes de entregar.
- **Dependências:** mantenha o `lockfile` (`package-lock.json`, `pnpm-lock.yaml`, `poetry.lock`, `uv.lock` ou equivalente) sincronizado e preserve a versão `major` atual salvo pedido explícito do usuário.
- **Evidência real:** registre o comando executado (teste de regressão, typecheck, lint ou build) que comprovou a entrega.
