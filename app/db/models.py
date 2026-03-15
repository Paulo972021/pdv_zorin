from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Produto:
    id: int | None
    nome: str
    preco: float
    ncm: str | None
    estoque: float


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
