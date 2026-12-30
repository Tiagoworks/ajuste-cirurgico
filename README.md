# Engenharia e planejamento

Skill Agent Ajuste Cirúrgico: conduz o desenvolvimento diário de software da validação de requisitos ao código limpo, seguro e testado. Acione para planejar, refatorar, corrigir bugs com diff cirúrgico, ou aplicar TDD/Playwright. Não use para backend completo (`backend-apis`), UI (`sites-e-apps`), auditoria multi-ciclo (`multi-agentes`), compactação para IA (`compactar-para-ia`), scripts ou automações standalone (`automacao-scripts`) nem push/GitHub (`github-release`).

**Tipo:** Skill Agent com **Agent Loop por nível** (Nível 1: 1 passada com auto-promoção ao Nível 2 se falhar; Nível 2: até **2 rodadas**; Nível 3: até **3 rodadas**), gates `PASS`/`CORRIGIR` e saída limpa `REVISAR` com loop cirúrgico apenas no ponto reprovado.

**Carregamento progressivo e otimização de contexto:** esta skill é compactada para manter o `SKILL.md` enxuto e carregar apenas a referência necessária sob demanda, sem encher a janela de contexto.

## Estrutura da skill

- `SKILL.md`
- `README.md`
- `LICENSE`
- `scripts/diff_guard.py`
- `references/disciplina-de-codigo-cirurgico.md`
- `references/planejamento-tdd-e-execucao.md`
- `references/sabatina-de-requisitos.md`

## Licença

Consulte o arquivo `LICENSE` neste diretório.
