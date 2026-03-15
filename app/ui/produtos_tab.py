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
        layout.addWidget(QLabel("Cadastro com campos fiscais para preparação de NF-e."))

        form_layout = QFormLayout()
        self.nome_input = QLineEdit()
        self.preco_input = QLineEdit()
        self.ncm_input = QLineEdit()
        self.estoque_input = QLineEdit()
        self.codigo_interno_input = QLineEdit()
        self.unidade_comercial_input = QLineEdit()
        self.cest_input = QLineEdit()
        self.cfop_input = QLineEdit()
        self.origem_input = QLineEdit()
        self.csosn_input = QLineEdit()
        self.cst_pis_input = QLineEdit()
        self.cst_cofins_input = QLineEdit()
        self.aliquota_icms_input = QLineEdit()
        self.aliquota_pis_input = QLineEdit()
        self.aliquota_cofins_input = QLineEdit()

        self.nome_input.setPlaceholderText("Nome")
        self.preco_input.setPlaceholderText("Preço")
        self.ncm_input.setPlaceholderText("NCM")
        self.estoque_input.setPlaceholderText("Estoque")
        self.codigo_interno_input.setPlaceholderText("Código interno")
        self.unidade_comercial_input.setPlaceholderText("UN")
        self.cest_input.setPlaceholderText("CEST")
        self.cfop_input.setPlaceholderText("CFOP")
        self.origem_input.setPlaceholderText("Origem")
        self.csosn_input.setPlaceholderText("CSOSN")
        self.cst_pis_input.setPlaceholderText("CST PIS")
        self.cst_cofins_input.setPlaceholderText("CST COFINS")
        self.aliquota_icms_input.setPlaceholderText("Alíquota ICMS")
        self.aliquota_pis_input.setPlaceholderText("Alíquota PIS")
        self.aliquota_cofins_input.setPlaceholderText("Alíquota COFINS")

        form_layout.addRow("Nome:", self.nome_input)
        form_layout.addRow("Preço:", self.preco_input)
        form_layout.addRow("NCM:", self.ncm_input)
        form_layout.addRow("Estoque:", self.estoque_input)
        form_layout.addRow("Código interno:", self.codigo_interno_input)
        form_layout.addRow("Unidade comercial:", self.unidade_comercial_input)
        form_layout.addRow("CEST:", self.cest_input)
        form_layout.addRow("CFOP:", self.cfop_input)
        form_layout.addRow("Origem:", self.origem_input)
        form_layout.addRow("CSOSN:", self.csosn_input)
        form_layout.addRow("CST PIS:", self.cst_pis_input)
        form_layout.addRow("CST COFINS:", self.cst_cofins_input)
        form_layout.addRow("Alíquota ICMS:", self.aliquota_icms_input)
        form_layout.addRow("Alíquota PIS:", self.aliquota_pis_input)
        form_layout.addRow("Alíquota COFINS:", self.aliquota_cofins_input)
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

        self.tabela = QTableWidget(0, 8)
        self.tabela.setHorizontalHeaderLabels(
            ["ID", "Nome", "Preço", "NCM", "Estoque", "Código", "Unidade", "CFOP"]
        )
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.tabela)

        self.salvar_button.clicked.connect(self.salvar_produto)
        self.atualizar_button.clicked.connect(self.atualizar_produto_selecionado)
        self.excluir_button.clicked.connect(self.excluir_produto_selecionado)
        self.limpar_button.clicked.connect(self.limpar_formulario)
        self.tabela.itemSelectionChanged.connect(self.carregar_item_selecionado)

    def _read_float(self, field: QLineEdit, default: float = 0.0) -> float:
        text = field.text().strip()
        if not text:
            return default
        return float(text)

    def _collect_produto_payload(self) -> dict[str, object] | None:
        nome = self.nome_input.text().strip()
        if not nome:
            self._show_warning("Informe o nome do produto.")
            return None

        try:
            return {
                "nome": nome,
                "preco": self._read_float(self.preco_input, 0),
                "ncm": self.ncm_input.text().strip() or None,
                "estoque": self._read_float(self.estoque_input, 0),
                "codigo_interno": self.codigo_interno_input.text().strip() or None,
                "unidade_comercial": self.unidade_comercial_input.text().strip() or None,
                "cest": self.cest_input.text().strip() or None,
                "cfop": self.cfop_input.text().strip() or None,
                "origem": self.origem_input.text().strip() or None,
                "csosn": self.csosn_input.text().strip() or None,
                "cst_pis": self.cst_pis_input.text().strip() or None,
                "cst_cofins": self.cst_cofins_input.text().strip() or None,
                "aliquota_icms": self._read_float(self.aliquota_icms_input, 0),
                "aliquota_pis": self._read_float(self.aliquota_pis_input, 0),
                "aliquota_cofins": self._read_float(self.aliquota_cofins_input, 0),
            }
        except ValueError:
            self._show_warning("Preço, estoque e alíquotas devem ser numéricos.")
            return None

    def salvar_produto(self) -> None:
        payload = self._collect_produto_payload()
        if payload is None:
            return

        try:
            if self._produto_id_em_edicao is None:
                cadastrar_produto(**payload)
            else:
                editar_produto(produto_id=self._produto_id_em_edicao, **payload)
        except Exception:
            self._show_warning("Erro ao salvar produto.")
            return

        self.limpar_formulario()
        self.recarregar_tabela()

    def carregar_item_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            return

        produto_id = int(self.tabela.item(row, 0).text())
        self._produto_id_em_edicao = produto_id

        produto = next((p for p in listar_produtos() if p.id == produto_id), None)
        if produto is None:
            return

        self.nome_input.setText(produto.nome)
        self.preco_input.setText(str(produto.preco))
        self.ncm_input.setText(produto.ncm or "")
        self.estoque_input.setText(str(produto.estoque))
        self.codigo_interno_input.setText(produto.codigo_interno or "")
        self.unidade_comercial_input.setText(produto.unidade_comercial or "")
        self.cest_input.setText(produto.cest or "")
        self.cfop_input.setText(produto.cfop or "")
        self.origem_input.setText(produto.origem or "")
        self.csosn_input.setText(produto.csosn or "")
        self.cst_pis_input.setText(produto.cst_pis or "")
        self.cst_cofins_input.setText(produto.cst_cofins or "")
        self.aliquota_icms_input.setText(str(produto.aliquota_icms))
        self.aliquota_pis_input.setText(str(produto.aliquota_pis))
        self.aliquota_cofins_input.setText(str(produto.aliquota_cofins))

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
            self.tabela.setItem(i, 5, QTableWidgetItem(produto.codigo_interno or ""))
            self.tabela.setItem(i, 6, QTableWidgetItem(produto.unidade_comercial or ""))
            self.tabela.setItem(i, 7, QTableWidgetItem(produto.cfop or ""))

    def limpar_formulario(self) -> None:
        self._produto_id_em_edicao = None
        for field in (
            self.nome_input,
            self.preco_input,
            self.ncm_input,
            self.estoque_input,
            self.codigo_interno_input,
            self.unidade_comercial_input,
            self.cest_input,
            self.cfop_input,
            self.origem_input,
            self.csosn_input,
            self.cst_pis_input,
            self.cst_cofins_input,
            self.aliquota_icms_input,
            self.aliquota_pis_input,
            self.aliquota_cofins_input,
        ):
            field.clear()

        self.tabela.clearSelection()

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)
