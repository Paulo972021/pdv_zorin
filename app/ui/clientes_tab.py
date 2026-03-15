from __future__ import annotations

from PySide6.QtCore import QSignalBlocker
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

from app.services.clientes_service import (
    CONSUMIDOR_NAO_IDENTIFICADO_NOME,
    cadastrar_cliente,
    editar_cliente,
    excluir_cliente,
    listar_clientes,
    normalizar_cpf_cnpj,
)


class ClientesTab(QWidget):
    """Aba de clientes com operações de cadastro, edição, listagem e exclusão."""

    def __init__(self) -> None:
        super().__init__()
        self._cliente_id_em_edicao: int | None = None
        self._build_ui()
        self.recarregar_tabela()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Clientes"))
        layout.addWidget(QLabel("CPF/CNPJ e endereço são opcionais. Consumidor não identificado é fixo."))

        form_layout = QFormLayout()
        self.nome_input = QLineEdit()
        self.cpf_cnpj_input = QLineEdit()
        self.endereco_input = QLineEdit()

        self.nome_input.setPlaceholderText("Nome")
        self.cpf_cnpj_input.setPlaceholderText("CPF/CNPJ (opcional)")
        self.endereco_input.setPlaceholderText("Endereço (opcional)")

        form_layout.addRow("Nome:", self.nome_input)
        form_layout.addRow("CPF/CNPJ:", self.cpf_cnpj_input)
        form_layout.addRow("Endereço:", self.endereco_input)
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

        self.tabela = QTableWidget(0, 4)
        self.tabela.setHorizontalHeaderLabels(["ID", "Nome", "CPF/CNPJ", "Endereço"])
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.tabela)

        self.salvar_button.clicked.connect(self.salvar_cliente)
        self.atualizar_button.clicked.connect(self.atualizar_cliente_selecionado)
        self.excluir_button.clicked.connect(self.excluir_cliente_selecionado)
        self.limpar_button.clicked.connect(self.limpar_formulario)
        self.tabela.itemSelectionChanged.connect(self.carregar_item_selecionado)
        self.cpf_cnpj_input.editingFinished.connect(self.aplicar_mascara_cpf_cnpj)

    def aplicar_mascara_cpf_cnpj(self) -> None:
        valor_mascarado = normalizar_cpf_cnpj(self.cpf_cnpj_input.text())
        self.cpf_cnpj_input.setText(valor_mascarado or "")

    def salvar_cliente(self) -> None:
        nome = self.nome_input.text().strip()
        if not nome:
            self._show_warning("Informe o nome do cliente.")
            return

        cpf_cnpj = self.cpf_cnpj_input.text().strip() or None
        endereco = self.endereco_input.text().strip() or None

        try:
            if self._cliente_id_em_edicao is None:
                cadastrar_cliente(nome=nome, cpf_cnpj=cpf_cnpj, endereco=endereco)
            else:
                editar_cliente(
                    cliente_id=self._cliente_id_em_edicao,
                    nome=nome,
                    cpf_cnpj=cpf_cnpj,
                    endereco=endereco,
                )
        except Exception:
            self._show_warning("Erro ao salvar cliente.")
            return

        self.limpar_formulario()
        self.recarregar_tabela()

    def carregar_item_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            return

        self._cliente_id_em_edicao = int(self.tabela.item(row, 0).text())
        self.nome_input.setText(self.tabela.item(row, 1).text())
        self.cpf_cnpj_input.setText(self.tabela.item(row, 2).text())
        self.endereco_input.setText(self.tabela.item(row, 3).text())

    def atualizar_cliente_selecionado(self) -> None:
        if self._cliente_id_em_edicao is None:
            self._show_warning("Selecione um cliente na tabela para atualizar.")
            return
        self.salvar_cliente()

    def excluir_cliente_selecionado(self) -> None:
        row = self.tabela.currentRow()
        if row < 0:
            self._show_warning("Selecione um cliente na tabela para excluir.")
            return

        cliente_id = int(self.tabela.item(row, 0).text())
        cliente_nome = self.tabela.item(row, 1).text()

        if cliente_nome == CONSUMIDOR_NAO_IDENTIFICADO_NOME:
            self._show_warning("O cliente padrão 'Consumidor não identificado' não pode ser excluído.")
            return

        excluir_cliente(cliente_id)
        self.limpar_formulario()
        self.recarregar_tabela()

    def recarregar_tabela(self) -> None:
        clientes = listar_clientes()
        self.tabela.setRowCount(len(clientes))

        for i, cliente in enumerate(clientes):
            self.tabela.setItem(i, 0, QTableWidgetItem(str(cliente.id)))
            self.tabela.setItem(i, 1, QTableWidgetItem(cliente.nome))
            self.tabela.setItem(i, 2, QTableWidgetItem(cliente.cpf_cnpj or ""))
            self.tabela.setItem(i, 3, QTableWidgetItem(cliente.endereco or ""))

    def limpar_formulario(self) -> None:
        self._cliente_id_em_edicao = None
        self.nome_input.clear()
        with QSignalBlocker(self.cpf_cnpj_input):
            self.cpf_cnpj_input.clear()
        self.endereco_input.clear()
        self.tabela.clearSelection()

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)
