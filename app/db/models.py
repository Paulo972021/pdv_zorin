from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Produto:
    id: int | None
    nome: str
    preco: float
    ncm: str | None
    estoque: float
    codigo_interno: str | None
    unidade_comercial: str | None
    cest: str | None
    cfop: str | None
    origem: str | None
    csosn: str | None
    cst_pis: str | None
    cst_cofins: str | None
    aliquota_icms: float
    aliquota_pis: float
    aliquota_cofins: float
=======


@dataclass(slots=True)
class Cliente:
    id: int | None
    nome: str
    cpf_cnpj: str | None
    endereco: str | None


@dataclass(slots=True)
class Venda:
    id: int | None
    cliente_id: int
    data: str
    total: float


@dataclass(slots=True)
class ItemVenda:
    id: int | None
    venda_id: int
    produto_id: int
    quantidade: float
    preco: float
