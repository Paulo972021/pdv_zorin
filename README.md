# PDV Zorin (MVP)

Sistema desktop em Python para **gestão de produtos, clientes, vendas** e **preparação local de dados de NF-e**.

> Projeto Linux-first, compatível com **Zorin OS**, com foco em MVP rápido e modular.

## Funcionalidades do MVP

- Cadastro, edição, listagem e exclusão de produtos.
- Cadastro, edição, listagem e exclusão de clientes.
- Registro de vendas com itens e cálculo automático de total.
- Preparação local da estrutura JSON de NF-e a partir de vendas já salvas.
- Geração local de XML da NF-e.
- Assinatura local do XML da NF-e com certificado A1 (.pfx).
- Autorização da NF-e em ambiente de homologação (sem produção).

## Requisitos

- Python **3.11+**
- `pip`

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Como executar

```bash
python -m app.main
```

Ou com script de inicialização:

```bash
bash run.sh
```

## Como rodar os testes

```bash
pytest
```


## Fluxo fiscal atual (homologação)

1. Gere o JSON da NF-e na aba **Preparar NF-e**.
2. Gere o XML local.
3. Assine o XML com certificado A1 (.pfx + senha).
4. Informe a **UF** e execute **Autorizar em homologação**.

Campos necessários na etapa de autorização:
- caminho do certificado A1 (.pfx);
- senha do certificado;
- UF da autorização (ex.: `PR`, `SP`).

## Como validar homologação real

1. Selecione uma venda já salva na aba **Preparar NF-e**.
2. Preencha o caminho do certificado A1 (.pfx).
3. Preencha a senha do certificado.
4. Preencha a UF de autorização (ex.: `PR`).
5. Clique em **Gerar XML**.
6. Clique em **Assinar XML**.
7. Clique em **Autorizar em homologação**.
8. Verifique os artefatos de auditoria:
   - `nfe_xml/` (XML de envio base)
   - `nfe_xml_assinado/` (XML assinado)
   - `nfe_retorno/` (retorno bruto da autorização)
   - `nfe_logs/` (log detalhado por venda)

## Fluxo recomendado de teste em homologação

1. Abra a aba **Preparar NF-e** e clique em **Atualizar vendas**.
2. Selecione a venda que deseja validar.
3. Clique em **Gerar JSON** e confirme o arquivo em `nfe_json/`.
4. Clique em **Gerar XML** e confirme o arquivo em `nfe_xml/`.
5. Clique em **Assinar XML** e confirme o arquivo em `nfe_xml_assinado/`.
6. Informe certificado, senha e UF e clique em **Autorizar em homologação**.
7. Confira o retorno em `nfe_retorno/` e o diagnóstico completo em `nfe_logs/`.

O log por venda (`nfe_logs/log_venda_{id}.txt`) registra rastreabilidade do fluxo
(JSON -> XML -> assinado -> retorno), status, motivo e campos fiscais principais por item.

=======
## Estrutura do projeto

```text
app/
  main.py
  ui/
  db/
  services/

tests/
requirements.txt
run.sh
README.md
```

## Limitações da versão atual

- Fluxo em homologação/local.
- Sem uso em produção (somente homologação).
- Sem validação completa de regras fiscais e de schema XSD.
- Sem uso de API externa.
- Emitente ainda provisório no código para esta fase.
