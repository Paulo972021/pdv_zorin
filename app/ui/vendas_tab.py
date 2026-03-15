from __future__ import annotations

from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.services.vendas_service import (
    calcular_total_venda,
    listar_clientes_para_selecao,
    listar_produtos_para_selecao,
    salvar_venda,
)


class VendasTab(QWidget):
    """Aba de vendas com seleção de cliente/produto e persistência dos itens."""

    def __init__(self) -> None:
        super().__init__()
        self._itens_venda: list[dict[str, float | int | str]] = []
        self._build_ui()
        self.recarregar_dados()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Vendas"))
        layout.addWidget(QLabel("Selecione cliente, adicione itens e salve a venda."))

        form_layout = QFormLayout()
        self.cliente_combo = QComboBox()
        self.produto_combo = QComboBox()
        self.quantidade_input = QLineEdit()
        self.quantidade_input.setPlaceholderText("Quantidade")

        form_layout.addRow("Cliente:", self.cliente_combo)
        form_layout.addRow("Produto:", self.produto_combo)
        form_layout.addRow("Quantidade:", self.quantidade_input)
        layout.addLayout(form_layout)

        buttons_layout = QHBoxLayout()
        self.adicionar_item_button = QPushButton("Adicionar item")
        self.remover_item_button = QPushButton("Remover item selecionado")
        self.limpar_venda_button = QPushButton("Limpar venda")
        self.salvar_venda_button = QPushButton("Salvar venda")

        buttons_layout.addWidget(self.adicionar_item_button)
        buttons_layout.addWidget(self.remover_item_button)
        buttons_layout.addWidget(self.limpar_venda_button)
        buttons_layout.addWidget(self.salvar_venda_button)
        layout.addLayout(buttons_layout)

        self.tabela = QTableWidget(0, 5)
        self.tabela.setHorizontalHeaderLabels(["Produto", "Quantidade", "Preço", "Subtotal", "Produto ID"])
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.tabela)

        total_layout = QHBoxLayout()
        total_layout.addWidget(QLabel("Total:"))
        self.total_input = QLineEdit("0.00")
        self.total_input.setReadOnly(True)
        total_layout.addWidget(self.total_input)
        layout.addLayout(total_layout)

        self.adicionar_item_button.clicked.connect(self.adicionar_item)
        self.remover_item_button.clicked.connect(self.remover_item_selecionado)
        self.limpar_venda_button.clicked.connect(self.limpar_venda)
        self.salvar_venda_button.clicked.connect(self.salvar_venda_atual)

    def recarregar_dados(self) -> None:
        self.cliente_combo.clear()
        for cliente in listar_clientes_para_selecao():
            self.cliente_combo.addItem(cliente.nome, cliente.id)

        self.produto_combo.clear()
        for produto in listar_produtos_para_selecao():
            label = f"{produto.nome} - R$ {produto.preco:.2f}"
            self.produto_combo.addItem(label, {"id": produto.id, "nome": produto.nome, "preco": produto.preco})

    def adicionar_item(self) -> None:
        produto_data = self.produto_combo.currentData()
        if not produto_data:
            self._show_warning("Cadastre produtos para adicionar itens à venda.")
            return

        try:
            quantidade = float(self.quantidade_input.text().strip())
        except ValueError:
            self._show_warning("Informe uma quantidade numérica válida.")
            return

        if quantidade <= 0:
            self._show_warning("A quantidade deve ser maior que zero.")
            return

        item = {
            "produto_id": int(produto_data["id"]),
            "produto_nome": str(produto_data["nome"]),
            "quantidade": quantidade,
            "preco": float(produto_data["preco"]),
        }
        self._itens_venda.append(item)
        self.quantidade_input.clear()
        self._refresh_tabela_e_total()

    def remover_item_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            self._show_warning("Selecione um item na tabela para remover.")
            return

        self._itens_venda.pop(row)
        self._refresh_tabela_e_total()

    def salvar_venda_atual(self) -> None:
        cliente_id = self.cliente_combo.currentData()
        if cliente_id is None:
            self._show_warning("Selecione um cliente para salvar a venda.")
            return

        try:
            venda_id = salvar_venda(
                int(cliente_id),
                [
                    {
                        "produto_id": int(item["produto_id"]),
                        "quantidade": float(item["quantidade"]),
                        "preco": float(item["preco"]),
                    }
                    for item in self._itens_venda
                ],
            )
        except ValueError as exc:
            self._show_warning(str(exc))
            return
        except Exception:
            self._show_warning("Erro ao salvar venda.")
            return

        self.limpar_venda()
        self._show_info(f"Venda #{venda_id} salva com sucesso.")

    def limpar_venda(self) -> None:
        self._itens_venda.clear()
        self.quantidade_input.clear()
        self._refresh_tabela_e_total()

    def _refresh_tabela_e_total(self) -> None:
        self.tabela.setRowCount(len(self._itens_venda))
        for i, item in enumerate(self._itens_venda):
            subtotal = float(item["quantidade"]) * float(item["preco"])
            self.tabela.setItem(i, 0, QTableWidgetItem(str(item["produto_nome"])))
            self.tabela.setItem(i, 1, QTableWidgetItem(f"{float(item['quantidade']):.2f}"))
            self.tabela.setItem(i, 2, QTableWidgetItem(f"{float(item['preco']):.2f}"))
            self.tabela.setItem(i, 3, QTableWidgetItem(f"{subtotal:.2f}"))
            self.tabela.setItem(i, 4, QTableWidgetItem(str(item["produto_id"])))

        total = calcular_total_venda(self._itens_venda)
        self.total_input.setText(f"{total:.2f}")

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)

    def _show_info(self, message: str) -> None:
        QMessageBox.information(self, "Informação", message)
