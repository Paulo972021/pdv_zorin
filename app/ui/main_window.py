from __future__ import annotations

from PySide6.QtWidgets import QMainWindow, QTabWidget

from app.ui.clientes_tab import ClientesTab
from app.ui.nfe_tab import NFeTab
from app.ui.produtos_tab import ProdutosTab
from app.ui.vendas_tab import VendasTab


class MainWindow(QMainWindow):
    """Janela principal com as abas iniciais do sistema."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("PDV Zorin - Gestão de Vendas e NF-e")
        self.resize(1200, 760)

        tabs = QTabWidget()
        tabs.addTab(ProdutosTab(), "Produtos")
        tabs.addTab(ClientesTab(), "Clientes")
        tabs.addTab(VendasTab(), "Vendas")
        tabs.addTab(NFeTab(), "Preparar NF-e")

        self.setCentralWidget(tabs)
