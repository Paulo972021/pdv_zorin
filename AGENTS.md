# AGENTS.md — Diretrizes do Projeto PDV Zorin

## 1) Objetivo do projeto
Construir um **MVP rápido e modular** de um sistema desktop para:
- gerenciamento de produtos;
- gerenciamento de clientes;
- registro de vendas;
- preparação local de dados para NF-e.

O foco desta fase é entrega funcional local, com arquitetura simples de evoluir.

## 2) Stack oficial
- **Python 3.11+**
- **PySide6** para interface desktop
- **SQLite (local)** para persistência
- **pytest** para testes automatizados
- **Linux-first**, com compatibilidade explícita para **Zorin OS**

## 3) Estrutura esperada de pastas
```text
app/
  main.py
  ui/
  db/
  services/

tests/
```

## 4) Regras de implementação
- Manter código **modular** e organizado por domínio.
- Interface sempre em **PySide6**.
- Banco de dados deve ser **SQLite local** (arquivo no projeto).
- **Não usar API externa** nesta fase.
- **Não implementar integração com SEFAZ** nesta fase.
- Priorizar legibilidade, baixo acoplamento e funções pequenas.
- Evitar dependências externas desnecessárias.

## 5) Regras de testes
- Toda alteração de comportamento deve incluir criação/ajuste de testes em `tests/`.
- Usar **pytest** como padrão.
- Garantir que os testes sejam reproduzíveis em ambiente local Linux.
- Sempre validar fluxo principal e casos de erro esperados.

## 6) Regra de escopo (não alterar módulos não solicitados)
- Alterar **somente** os arquivos necessários para atender à tarefa.
- Não refatorar módulos fora do escopo sem solicitação explícita.
- Se identificar melhoria fora do escopo, registrar como pendência/sugestão.

## 7) Formato obrigatório de devolutiva em cada tarefa
A resposta final deve conter, nesta ordem:

1. **Resumo do que foi feito**
2. **Arquivos criados/alterados**
3. **Como executar**
4. **Como testar**
5. **Pendências**

## 8) Critério de pronto (Definition of Done)
Considerar a tarefa pronta quando:
- aplicação abre corretamente;
- abas principais funcionam;
- banco SQLite é criado automaticamente na inicialização;
- testes automatizados passam com sucesso.
