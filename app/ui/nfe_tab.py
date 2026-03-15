from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.services.nfe_service import (
    assinar_xml_nfe,
    autorizar_nfe_homologacao,
    gerar_estrutura_nfe,
    gerar_json_nfe,
    gerar_xml_nfe,
    listar_vendas_para_selecao,
)


class NFeTab(QWidget):
    """Aba para preparar e visualizar JSON/XML da NF-e a partir de vendas salvas."""

    def __init__(self) -> None:
        super().__init__()
        self._build_ui()
        self.atualizar_lista_vendas()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Preparar NF-e"))
        layout.addWidget(QLabel("Selecione uma venda e gere a estrutura JSON/XML local da NF-e."))

        top_layout = QHBoxLayout()
        self.venda_combo = QComboBox()
        self.gerar_button = QPushButton("Gerar JSON")
        self.gerar_xml_button = QPushButton("Gerar XML")
        self.atualizar_button = QPushButton("Atualizar vendas")
        self.copiar_button = QPushButton("Copiar JSON")

        top_layout.addWidget(QLabel("Venda:"))
        top_layout.addWidget(self.venda_combo)
        top_layout.addWidget(self.gerar_button)
        top_layout.addWidget(self.gerar_xml_button)
        top_layout.addWidget(self.atualizar_button)
        top_layout.addWidget(self.copiar_button)
        layout.addLayout(top_layout)

        assinatura_form = QFormLayout()
        self.certificado_path_input = QLineEdit()
        self.certificado_path_input.setPlaceholderText("/caminho/certificado_a1.pfx")
        self.senha_certificado_input = QLineEdit()
        self.senha_certificado_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.senha_certificado_input.setPlaceholderText("Senha do certificado")
        self.uf_input = QLineEdit()
        self.uf_input.setPlaceholderText("Ex.: PR")

        self.assinar_xml_button = QPushButton("Assinar XML")
        self.autorizar_homologacao_button = QPushButton("Autorizar em homologação")

        assinatura_form.addRow("Certificado A1 (.pfx):", self.certificado_path_input)
        assinatura_form.addRow("Senha do certificado:", self.senha_certificado_input)
        assinatura_form.addRow("UF:", self.uf_input)
        assinatura_form.addRow(self.assinar_xml_button)
        assinatura_form.addRow(self.autorizar_homologacao_button)
        layout.addLayout(assinatura_form)

        layout.addWidget(QLabel("Resumo da última operação de homologação:"))
        self.status_resumo_output = QTextEdit()
        self.status_resumo_output.setReadOnly(True)
        self.status_resumo_output.setMaximumHeight(110)
        self.status_resumo_output.setPlaceholderText("Status, motivo, log e retorno serão exibidos aqui.")
        layout.addWidget(self.status_resumo_output)

        self.json_output = QTextEdit()
        self.json_output.setReadOnly(True)
        self.json_output.setPlaceholderText("O JSON gerado da NF-e aparecerá aqui.")
        layout.addWidget(self.json_output)

        self.gerar_button.clicked.connect(self.gerar_json)
        self.gerar_xml_button.clicked.connect(self.gerar_xml)
        self.atualizar_button.clicked.connect(self.atualizar_lista_vendas)
        self.copiar_button.clicked.connect(self.copiar_json)
        self.assinar_xml_button.clicked.connect(self.assinar_xml)
        self.autorizar_homologacao_button.clicked.connect(self.autorizar_homologacao)

    def atualizar_lista_vendas(self) -> None:
        self.venda_combo.clear()
        vendas = listar_vendas_para_selecao()
        for venda in vendas:
            label = f"Venda #{venda['id']} - {venda['cliente_nome']} - R$ {venda['total']:.2f}"
            self.venda_combo.addItem(label, venda["id"])

    def gerar_json(self) -> None:
        venda_id = self.venda_combo.currentData()
        if venda_id is None:
            self._show_warning("Nenhuma venda disponível para gerar NF-e.")
            return

        try:
            estrutura = gerar_estrutura_nfe(int(venda_id))
            json_path = gerar_json_nfe(int(venda_id))
        except ValueError as exc:
            self._show_warning(str(exc))
            return
        except Exception:
            self._show_warning("Erro ao gerar NF-e.")
            return

        self.json_output.setPlainText(json.dumps(estrutura, ensure_ascii=False, indent=2))
        self.status_resumo_output.setPlainText(
            "\n".join(
                [
                    "Etapa concluída: JSON gerado",
                    f"Venda: {venda_id}",
                    f"Arquivo JSON: {json_path}",
                ]
            )
        )
        self._show_info(f"JSON da NF-e gerado com sucesso em: {json_path}")

    def gerar_xml(self) -> None:
        venda_id = self.venda_combo.currentData()
        if venda_id is None:
            self._show_warning("Nenhuma venda disponível para gerar XML da NF-e.")
            return

        try:
            xml_path = gerar_xml_nfe(int(venda_id))
        except ValueError as exc:
            self._show_warning(str(exc))
            return
        except Exception:
            self._show_warning("Erro ao gerar XML da NF-e.")
            return

        self.status_resumo_output.setPlainText("\n".join(["Etapa concluída: XML gerado", f"Venda: {venda_id}", f"Arquivo XML: {xml_path}"]))
        self._show_info(f"XML da NF-e gerado com sucesso em: {xml_path}. Próximo passo: assinar XML.")

    def assinar_xml(self) -> None:
        venda_id = self.venda_combo.currentData()
        if venda_id is None:
            self._show_warning("Nenhuma venda disponível para assinar XML.")
            return

        certificado_path = self.certificado_path_input.text().strip()
        senha = self.senha_certificado_input.text().strip()

        try:
            xml_assinado_path = assinar_xml_nfe(
                int(venda_id),
                certificado_path=certificado_path,
                senha_certificado=senha,
            )
        except ValueError as exc:
            self._show_warning(str(exc))
            return
        except Exception:
            self._show_warning("Erro ao assinar XML da NF-e.")
            return

        self.status_resumo_output.setPlainText("\n".join(["Etapa concluída: XML assinado", f"Venda: {venda_id}", f"Arquivo assinado: {xml_assinado_path}"]))
        self._show_info(f"XML assinado com sucesso em: {xml_assinado_path}. Próximo passo: autorizar em homologação.")

    def autorizar_homologacao(self) -> None:
        venda_id = self.venda_combo.currentData()
        if venda_id is None:
            self._show_warning("Nenhuma venda disponível para autorizar em homologação.")
            return

        certificado_path = self.certificado_path_input.text().strip()
        senha = self.senha_certificado_input.text().strip()
        uf = self.uf_input.text().strip()

        try:
            resultado = autorizar_nfe_homologacao(
                int(venda_id),
                certificado_path=certificado_path,
                senha_certificado=senha,
                uf=uf,
            )
        except ValueError as exc:
            self._show_warning(str(exc))
            return
        except Exception:
            self._show_warning("Erro ao autorizar NF-e em homologação.")
            return

        status = str(resultado["status"])
        motivo = str(resultado["motivo"])
        arquivo_log = str(resultado["arquivo_log"])
        arquivo_retorno = str(resultado["arquivo_retorno"])
        arquivo_json = str(resultado.get("arquivo_json", ""))
        arquivo_xml = str(resultado.get("arquivo_envio", ""))
        arquivo_assinado = str(resultado.get("arquivo_assinado", ""))

        self.status_resumo_output.setPlainText(
            "\n".join(
                [
                    f"Status: {status}",
                    f"Motivo: {motivo}",
                    f"Arquivo JSON: {arquivo_json or '(não gerado)'}",
                    f"Arquivo XML: {arquivo_xml or '(não gerado)'}",
                    f"Arquivo assinado: {arquivo_assinado or '(não gerado)'}",
                    f"Arquivo de log: {arquivo_log}",
                    f"Arquivo de retorno: {arquivo_retorno or '(não gerado)'}",
                ]
            )
        )

        if bool(resultado["sucesso"]):
            self._show_info(
                "NF-e autorizada em homologação com sucesso. "
                f"Retorno salvo em: {resultado['arquivo_retorno']}. Log: {arquivo_log}"
            )
            return

        self._show_warning(
            "Autorização em homologação retornou erro. "
            f"Status: {status}. Motivo: {motivo}. Log: {arquivo_log}"
        )

    def copiar_json(self) -> None:
        content = self.json_output.toPlainText().strip()
        if not content:
            self._show_warning("Gere o JSON antes de copiar.")
            return

        clipboard = QApplication.clipboard()
        clipboard.setText(content)
        self._show_info("JSON copiado para a área de transferência.")

    def _show_warning(self, message: str) -> None:
        QMessageBox.warning(self, "Atenção", message)

    def _show_info(self, message: str) -> None:
        QMessageBox.information(self, "Informação", message)
