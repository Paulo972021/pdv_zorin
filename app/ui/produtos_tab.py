from __future__ import annotations

from PySide6.QtWidgets import (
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

from app.services.produtos_service import (
    cadastrar_produto,
    editar_produto,
    excluir_produto,
    listar_produtos,
)


class ProdutosTab(QWidget):
    """Aba de produtos com operações de cadastro, edição, listagem e exclusão."""

    def __init__(self) -> None:
        super().__init__()
        self._produto_id_em_edicao: int | None = None
        self._build_ui()
        self.recarregar_tabela()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Produtos"))
        layout.addWidget(QLabel("Gerencie os produtos cadastrados localmente."))

        form_layout = QFormLayout()
        self.nome_input = QLineEdit()
        self.preco_input = QLineEdit()
        self.ncm_input = QLineEdit()
        self.estoque_input = QLineEdit()

        self.nome_input.setPlaceholderText("Nome")
        self.preco_input.setPlaceholderText("Preço")
        self.ncm_input.setPlaceholderText("NCM")
        self.estoque_input.setPlaceholderText("Estoque")

        form_layout.addRow("Nome:", self.nome_input)
        form_layout.addRow("Preço:", self.preco_input)
        form_layout.addRow("NCM:", self.ncm_input)
        form_layout.addRow("Estoque:", self.estoque_input)
        layout.addLayout(form_layout)

        buttons_layout = QHBoxLayout()
        self.salvar_button = QPushButton("Salvar")
        self.atualizar_button = QPushButton("Atualizar selecionado")
        self.excluir_button = QPushButton("Excluir selecionado")
        self.limpar_button = QPushButton("Limpar")

        buttons_layout.addWidget(self.salvar_button)
        buttons_layout.addWidget(self.atualizar_button)
        buttons_layout.addWidget(self.excluir_button)
        buttons_layout.addWidget(self.limpar_button)
        layout.addLayout(buttons_layout)

        self.tabela = QTableWidget(0, 5)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome", "Preço", "NCM", "Estoque"])
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.tabela)

        self.salvar_button.clicked.connect(self.salvar_produto)
        self.atualizar_button.clicked.connect(self.atualizar_produto_selecionado)
        self.excluir_button.clicked.connect(self.excluir_produto_selecionado)
        self.limpar_button.clicked.connect(self.limpar_formulario)
        self.tabela.itemSelectionChanged.connect(self.carregar_item_selecionado)

    def salvar_produto(self) -> None:
        nome = self.nome_input.text().strip()
        if not nome:
            self._show_warning("Informe o nome do produto.")
            return

        try:
            preco = float(self.preco_input.text().strip() or "0")
            estoque = float(self.estoque_input.text().strip() or "0")
        except ValueError:
            self._show_warning("Preço e estoque devem ser valores numéricos.")
            return

        ncm = self.ncm_input.text().strip() or None

        try:
            if self._produto_id_em_edicao is None:
                cadastrar_produto(nome=nome, preco=preco, ncm=ncm, estoque=estoque)
            else:
                editar_produto(
                    produto_id=self._produto_id_em_edicao,
                    nome=nome,
                    preco=preco,
                    ncm=ncm,
                    estoque=estoque,
                )
        except Exception:
            self._show_warning("Erro ao salvar produto.")
            return

        self.limpar_formulario()
        self.recarregar_tabela()

    def carregar_item_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            return

        self._produto_id_em_edicao = int(self.tabela.item(row, 0).text())
        self.nome_input.setText(self.tabela.item(row, 1).text())
        self.preco_input.setText(self.tabela.item(row, 2).text())
        self.ncm_input.setText(self.tabela.item(row, 3).text())
        self.estoque_input.setText(self.tabela.item(row, 4).text())

    def atualizar_produto_selecionado(self) -> None:
        if self._produto_id_em_edicao is None:
            self._show_warning("Selecione um produto na tabela para atualizar.")
            return
        self.salvar_produto()

    def excluir_produto_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            self._show_warning("Selecione um produto na tabela para excluir.")
            return

        produto_id = int(self.tabela.item(row, 0).text())
        excluir_produto(produto_id)
        self.limpar_formulario()
        self.recarregar_tabela()

    def recarregar_tabela(self) -> None:
        produtos = listar_produtos()
        self.tabela.setRowCount(len(produtos))

        for i, produto in enumerate(produtos):
            self.tabela.setItem(i, 0, QTableWidgetItem(str(produto.id)))
            self.tabela.setItem(i, 1, QTableWidgetItem(produto.nome))
            self.tabela.setItem(i, 2, QTableWidgetItem(f"{produto.preco:.2f}"))
            self.tabela.setItem(i, 3, QTableWidgetItem(produto.ncm or ""))
            self.tabela.setItem(i, 4, QTableWidgetItem(f"{produto.estoque:.2f}"))

    def limpar_formulario(self) -> None:
        self._produto_id_em_edicao = None
        self.nome_input.clear()
        self.preco_input.clear()
        self.ncm_input.clear()
        self.estoque_input.clear()
        self.tabela.clearSelection()

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)
