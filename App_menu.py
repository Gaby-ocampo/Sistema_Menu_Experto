import sys
import tempfile
from datetime import date, datetime
from html import escape as _escapar_html
from pathlib import Path
from PySide6.QtCore import QEvent, QPointF, QSize, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPalette, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGraphicsPathItem,
    QGraphicsRectItem,
    QGraphicsScene,
    QGraphicsSimpleTextItem,
    QGraphicsView,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QScrollArea,
    QSpinBox,
    QSizePolicy,
    QSplitter,
    QStackedWidget,
    QStyle,
    QStyleOptionButton,
    QStylePainter,
    QTabWidget,
    QTextBrowser,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from Motor_menu import (
    AjustePresupuestario,
    AlternativaSinLactosa,
    AlternativaSinTACC,
    AlternativaVegana,
    AlternativaVegetariana,
    BebidasSeleccionadas,
    CongelamientoPrecio,
    CostoBebidas,
    CostoTotalComida,
    CriteriosAdaptacion,
    DisponibilidadFecha,
    EntradaSeleccionada,
    EstadoPago,
    EstadoProceso,
    EstadoValidacionAlimentaria,
    EstadoValidacionPresupuestaria,
    Evento,
    InferenciaEvento,
    MesaDulceSeleccionada,
    ModalidadMenu,
    ModalidadServicioBebidas,
    ModificacionContratacion,
    MotorMenu,
    OpcionesMenuDeducidas,
    PataFlambeadaSeleccionada,
    PedidoBebidas,
    PlatoPrincipalSeleccionado,
    PostreSeleccionado,
    PreferenciasGastronomicas,
    PresupuestoCliente,
    PresupuestoTotalEstimado,
    PropuestaCateringSeleccionada,
    PropuestaFinal,
    RecepcionSeleccionada,
    RespuestaCliente,
    RestriccionAlimentaria,
    ServicioIncluido,
    SolicitudCambioEtiqueta,
    SolicitudServicios,
    TemporadaClimatica,
    TipoEventoIdentificado,
)


def _aplicar_tema_blanco_estatico(app: QApplication | None = None):
    """Fuerza paleta clara y fondo blanco estático sin importar el tema de Windows."""
    instancia = app or QApplication.instance()
    if instancia is None:
        return
    instancia.setStyle("Fusion")
    if hasattr(instancia, "styleHints") and hasattr(instancia.styleHints(), "setColorScheme"):
        instancia.styleHints().setColorScheme(Qt.ColorScheme.Light)

    paleta = QPalette()
    blanco = QColor("#ffffff")
    texto = QColor("#0f172a")
    superficie = QColor("#f8fafc")
    boton = QColor("#f1f5f9")
    borde = QColor("#cbd5e1")
    acento = QColor("#2563eb")
    deshabilitado = QColor("#94a3b8")

    paleta.setColor(QPalette.ColorRole.Window, blanco)
    paleta.setColor(QPalette.ColorRole.WindowText, texto)
    paleta.setColor(QPalette.ColorRole.Base, blanco)
    paleta.setColor(QPalette.ColorRole.AlternateBase, superficie)
    paleta.setColor(QPalette.ColorRole.ToolTipBase, blanco)
    paleta.setColor(QPalette.ColorRole.ToolTipText, texto)
    paleta.setColor(QPalette.ColorRole.Text, texto)
    paleta.setColor(QPalette.ColorRole.Button, boton)
    paleta.setColor(QPalette.ColorRole.ButtonText, texto)
    paleta.setColor(QPalette.ColorRole.BrightText, blanco)
    paleta.setColor(QPalette.ColorRole.Highlight, acento)
    paleta.setColor(QPalette.ColorRole.HighlightedText, blanco)
    paleta.setColor(QPalette.ColorRole.Mid, borde)
    paleta.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.WindowText, deshabilitado)
    paleta.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, deshabilitado)
    paleta.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.ButtonText, deshabilitado)
    instancia.setPalette(paleta)


# ─────────────────────────────────────────────────────────────
#  Widgets adaptables (Paso 3)
# ─────────────────────────────────────────────────────────────

class _ComboAdaptable(QComboBox):
    """ComboBox que se achica con el panel; la lista y el tooltip muestran el texto completo."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.setMinimumContentsLength(10)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def showPopup(self):
        ancho = self.view().sizeHintForColumn(0) + 40
        self.view().setMinimumWidth(max(self.width(), ancho))
        super().showPopup()

    def event(self, evento):
        if evento.type() == QEvent.Type.ToolTip:
            self.setToolTip(self.currentText())
        return super().event(evento)


class _CheckBoxAdaptable(QCheckBox):
    """CheckBox que recorta con '…' los textos largos; text() sigue devolviendo el texto completo."""

    def __init__(self, texto: str, parent=None):
        super().__init__(texto, parent)
        self.setToolTip(texto)

    def minimumSizeHint(self):
        return QSize(60, super().minimumSizeHint().height())

    def paintEvent(self, event):
        opcion = QStyleOptionButton()
        self.initStyleOption(opcion)
        area = self.style().subElementRect(QStyle.SubElement.SE_CheckBoxContents, opcion, self)
        opcion.text = self.fontMetrics().elidedText(
            opcion.text, Qt.TextElideMode.ElideRight, area.width()
        )
        QStylePainter(self).drawControl(QStyle.ControlElement.CE_CheckBox, opcion)


class _FilaBotonesAdaptable(QWidget):
    """Muestra los botones lado a lado y los apila cuando no entran a lo ancho."""

    def __init__(self, botones: list[QPushButton], parent=None):
        super().__init__(parent)
        self._botones = botones
        self._layout = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(0)
        for boton in botones:
            self._layout.addWidget(boton)

    def minimumSizeHint(self):
        ancho = max(b.sizeHint().width() for b in self._botones)
        return QSize(ancho, self._layout.minimumSize().height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        apilar = event.size().width() < sum(b.sizeHint().width() for b in self._botones)
        direccion = QBoxLayout.Direction.TopToBottom if apilar else QBoxLayout.Direction.LeftToRight
        if self._layout.direction() == direccion:
            return
        self._layout.setDirection(direccion)
        self._layout.setSpacing(6 if apilar else 0)
        for boton in self._botones:
            boton.setProperty("apilado", apilar)
            boton.style().unpolish(boton)
            boton.style().polish(boton)
        self.updateGeometry()


# ─────────────────────────────────────────────────────────────
#  Canvas del árbol de decisiones
# ─────────────────────────────────────────────────────────────

class _CanvasArbol(QGraphicsView):
    def __init__(self, scene: QGraphicsScene, parent=None):
        super().__init__(scene, parent)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(QColor("#ffffff")))

    def wheelEvent(self, event):
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.scale(factor, factor)


class VistaArbolDecisiones(QWidget):
    PALETA = {
        "inicial":    ("#dbeafe", "#2563eb", "#1e3a8a"),
        "intermedio": ("#fef3c7", "#d97706", "#78350f"),
        "final":      ("#dcfce7", "#16a34a", "#14532d"),
        "alerta":     ("#fee2e2", "#dc2626", "#7f1d1d"),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        barra = QHBoxLayout()
        for nombre, clave in [
            ("Regla / Inferencia", "inicial"),
            ("Ajuste / Recorte", "intermedio"),
            ("Propuesta / Cierre", "final"),
            ("Alerta / Rechazo", "alerta"),
        ]:
            bg, border, fg = self.PALETA[clave]
            badge = QLabel(f"  {nombre}  ")
            badge.setStyleSheet(
                f"background:{bg}; border:1px solid {border}; color:{fg}; "
                "border-radius:4px; font-weight:bold; font-size:13px; padding:4px 8px;"
            )
            barra.addWidget(badge)
        barra.addStretch()
        for txt, fn in [
            ("Zoom -", lambda: self.view.scale(1 / 1.2, 1 / 1.2)),
            ("Zoom +", lambda: self.view.scale(1.2, 1.2)),
        ]:
            b = QPushButton(txt)
            b.clicked.connect(fn)
            barra.addWidget(b)
        btn_aj = QPushButton("Ajustar vista")
        btn_aj.clicked.connect(self.ajustar_vista)
        barra.addWidget(btn_aj)
        layout.addLayout(barra)

        self.scene = QGraphicsScene(self)
        self.view = _CanvasArbol(self.scene, self)
        layout.addWidget(self.view)

    def ajustar_vista(self):
        rect = self.scene.itemsBoundingRect()
        if not rect.isNull():
            self.view.fitInView(rect.adjusted(-30, -30, 30, 30), Qt.AspectRatioMode.KeepAspectRatio)

    def actualizar_arbol(self, hechos, traza_detallada=None):
        """Renderiza las reglas disparadas como un diagrama de secuencia."""
        self.scene.clear()
        traza = traza_detallada or []

        font_header = QFont("Segoe UI", 11, QFont.Weight.Bold)
        font_rule = QFont("Segoe UI", 10, QFont.Weight.Bold)
        font_detail = QFont("Segoe UI", 9)

        if not traza:
            t = self.scene.addSimpleText("Ejecutá la inferencia para ver el diagrama de secuencia de reglas.", font_header)
            t.setBrush(QBrush(QColor("#64748b")))
            t.setPos(20, 20)
            self.ajustar_vista()
            return

        def resumir(texto, max_len=46):
            texto = str(texto).replace("\n", " ")
            return texto if len(texto) <= max_len else texto[: max_len - 3] + "..."

        orden_modulos = [
            "Recepción",
            "Armado Menú",
            "Adaptación",
            "Bebidas",
            "Selección y Costos",
            "Ajuste y Propuesta",
            "Contratación",
        ]
        presentes = {paso["modulo"] for paso in traza}
        participantes = ["Hechos Iniciales"] + [m for m in orden_modulos if m in presentes]
        for paso in traza:
            if paso["modulo"] not in participantes:
                participantes.append(paso["modulo"])

        col_idx = {nombre: idx for idx, nombre in enumerate(participantes)}

        box_w, box_h = 156, 40
        col_gap = 64
        row_h = 56
        top_y = 18
        start_y = top_y + box_h + 34
        left_margin = 24
        bottom_y = start_y + len(traza) * row_h + 18

        def cx(col: int) -> float:
            return left_margin + col * (box_w + col_gap) + box_w / 2

        # Dibujar líneas de vida (participantes arriba y abajo + línea punteada)
        pen_lifeline = QPen(QColor("#cbd5e1"), 1.5, Qt.PenStyle.DashLine)
        for idx, nombre in enumerate(participantes):
            x_center = cx(idx)
            x_box = x_center - box_w / 2
            es_inicio = (idx == 0)
            bg_hdr = "#eff6ff" if es_inicio else "#f8fafc"
            bd_hdr = "#2563eb" if es_inicio else "#475569"
            fg_hdr = "#1e3a8a" if es_inicio else "#0f172a"

            for y_box in (top_y, bottom_y):
                rect = QGraphicsRectItem(x_box, y_box, box_w, box_h)
                rect.setBrush(QBrush(QColor(bg_hdr)))
                rect.setPen(QPen(QColor(bd_hdr), 1.6))
                rect.setZValue(3)
                self.scene.addItem(rect)
                lbl = QGraphicsSimpleTextItem(nombre, rect)
                lbl.setFont(font_header)
                lbl.setBrush(QBrush(QColor(fg_hdr)))
                br = lbl.boundingRect()
                lbl.setPos(x_box + (box_w - br.width()) / 2, y_box + (box_h - br.height()) / 2)

            line_path = QPainterPath(QPointF(x_center, top_y + box_h))
            line_path.lineTo(QPointF(x_center, bottom_y))
            line_item = QGraphicsPathItem(line_path)
            line_item.setPen(pen_lifeline)
            line_item.setZValue(1)
            self.scene.addItem(line_item)

        hechos_iniciales = {
            "Evento", "DisponibilidadFecha", "SolicitudServicios", "ModalidadMenu",
            "RestriccionAlimentaria", "PreferenciasGastronomicas", "PedidoBebidas",
            "PresupuestoCliente", "RespuestaCliente", "CongelamientoPrecio",
            "EstadoPago", "ModificacionContratacion",
        }
        reglas_alerta = {
            "R3_fecha_no_disponible",
            "R32c_presupuesto_insuficiente",
            "R33c_registrar_rechazo",
            "R42_recargo_modificacion",
        }
        reglas_final = {
            "R33_presentar_propuesta_final",
            "R33b_registrar_aceptacion",
            "R41_confirmar_pago_y_fecha",
        }

        prev_col = 0
        for row_i, paso in enumerate(traza):
            y = start_y + row_i * row_h
            regla = paso["regla"]
            modulo = paso["modulo"]
            dst_col = col_idx[modulo]

            entradas = paso.get("hechos_entrada", [])
            if row_i == 0 or (entradas and all(h in hechos_iniciales for h in entradas)):
                src_col = 0
            else:
                src_col = prev_col

            if regla in reglas_alerta:
                tipo_color = "alerta"
            elif regla in reglas_final:
                tipo_color = "final"
            elif modulo == "Ajuste y Propuesta":
                tipo_color = "intermedio"
            else:
                tipo_color = "inicial"

            bg, border, fg = self.PALETA[tipo_color]
            tooltip = paso.get("tooltip", "")

            # Barra de activación en la línea de vida destino
            x_dst = cx(dst_col)
            act_rect = QGraphicsRectItem(x_dst - 5, y - 10, 10, 26)
            act_rect.setBrush(QBrush(QColor(bg)))
            act_rect.setPen(QPen(QColor(border), 1.4))
            act_rect.setToolTip(tooltip)
            act_rect.setZValue(4)
            self.scene.addItem(act_rect)

            pen_msg = QPen(QColor(border), 1.8)
            x_src = cx(src_col)

            if src_col == dst_col:
                # Auto-llamada (loop a la derecha de la línea de vida)
                loop_w, loop_h = 34, 18
                p_start = QPointF(x_dst + 5, y - 4)
                p_end = QPointF(x_dst + 5, y + loop_h - 4)
                path = QPainterPath(p_start)
                path.lineTo(x_dst + 5 + loop_w, y - 4)
                path.lineTo(x_dst + 5 + loop_w, y + loop_h - 4)
                path.lineTo(p_end)
                # Punta de flecha hacia la izquierda
                path.moveTo(p_end)
                path.lineTo(p_end.x() + 7, p_end.y() - 4)
                path.moveTo(p_end)
                path.lineTo(p_end.x() + 7, p_end.y() + 4)
                item_arrow = QGraphicsPathItem(path)
                item_arrow.setPen(pen_msg)
                item_arrow.setToolTip(tooltip)
                item_arrow.setZValue(3)
                self.scene.addItem(item_arrow)

                lbl_x = x_dst + 12
                lbl_y = y - 24
            else:
                # Flecha horizontal entre src_col y dst_col
                dir_x = 1 if dst_col > src_col else -1
                x1 = x_src + 5 * dir_x
                x2 = x_dst - 6 * dir_x
                path = QPainterPath(QPointF(x1, y))
                path.lineTo(QPointF(x2, y))
                # Punta de flecha
                path.moveTo(QPointF(x2, y))
                path.lineTo(QPointF(x2 - 8 * dir_x, y - 4.5))
                path.moveTo(QPointF(x2, y))
                path.lineTo(QPointF(x2 - 8 * dir_x, y + 4.5))
                item_arrow = QGraphicsPathItem(path)
                item_arrow.setPen(pen_msg)
                item_arrow.setToolTip(tooltip)
                item_arrow.setZValue(3)
                self.scene.addItem(item_arrow)

                lbl_x = min(x1, x2) + 10
                lbl_y = y - 20

            titulo_msg = f"[{paso['orden']}] {regla}"
            t_item = self.scene.addSimpleText(titulo_msg, font_rule)
            t_item.setBrush(QBrush(QColor(fg)))
            t_item.setPos(lbl_x, lbl_y)
            t_item.setToolTip(tooltip)
            t_item.setZValue(5)

            det_txt = resumir(paso.get("detalle", ""))
            d_item = self.scene.addSimpleText(det_txt, font_detail)
            d_item.setBrush(QBrush(QColor("#475569")))
            d_item.setPos(lbl_x, y + 4)
            d_item.setToolTip(tooltip)
            d_item.setZValue(5)

            prev_col = dst_col

        self.ajustar_vista()


# ─────────────────────────────────────────────────────────────
#  Ventana principal
# ─────────────────────────────────────────────────────────────

class VentanaSistemaExperto(QMainWindow):

    TITULOS_PASOS = [
        "Paso 1 de 4 — Evento y Disponibilidad",
        "Paso 2 de 4 — Menú, Restricciones y Bebidas",
        "Paso 3 de 4 — Aceptar o Rechazar Propuesta",
        "Paso 4 de 4 — Contratación",
    ]

    MESES = (
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    )

    MENUS_ESPECIALES_CENA = [
        "Sin preferencia", "Tradicional", "Vittel Toné", "Pollo dorado",
        "Pollo a la naranja", "Arrollado de pollo", "Napolitana", "Otros a elección",
    ]
    MENUS_ESPECIALES_LUNCH = [
        "Sin preferencia", "Empanadas", "Pizzetas", "Hamburguesas",
        "Brochets de pollo", "Sandwich de miga", "Papas fritas", "Arrolladitos",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema Experto de Eventos y Menú — Ingeniería del Conocimiento")
        self.resize(1380, 880)
        self._ultimo_motor: MotorMenu | None = None
        self._motor_ninos: MotorMenu | None = None
        self._motor_adultos: MotorMenu | None = None
        self._es_diferenciado_activo: bool = False

        # Estructuras para proteger cambios del usuario al re-ejecutar inferencia
        self._overrides_componentes: dict[str, str] = {}
        self._quitar_componentes: set[str] = set()
        self._bebidas_seleccionadas: list[str] = []
        self._nro_reinferencia: int = 0

        self._aplicar_estilos_accesibles()
        self._construir_ui()
        self.cargar_caso_base()

    def _generar_iconos_controles(self) -> tuple[str, str, str]:
        """Genera iconos PNG nítidos (flechas y tilde) para SpinBox, ComboBox y CheckBox."""
        carpeta = Path(tempfile.gettempdir()) / "sistema_menu_ui"
        carpeta.mkdir(parents=True, exist_ok=True)

        def guardar_icono(nombre: str, dibujar_fn) -> str:
            ruta = carpeta / nombre
            pm = QPixmap(14, 14)
            pm.fill(Qt.GlobalColor.transparent)
            p = QPainter(pm)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            dibujar_fn(p)
            p.end()
            pm.save(str(ruta), "PNG")
            return ruta.as_posix()

        pen_flecha = QPen(QColor("#334155"), 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

        def dibujar_arriba(p: QPainter):
            p.setPen(pen_flecha)
            p.drawPolyline([QPointF(3.5, 9.0), QPointF(7.0, 5.0), QPointF(10.5, 9.0)])

        def dibujar_abajo(p: QPainter):
            p.setPen(pen_flecha)
            p.drawPolyline([QPointF(3.5, 5.0), QPointF(7.0, 9.0), QPointF(10.5, 5.0)])

        def dibujar_check(p: QPainter):
            p.setPen(QPen(QColor("#ffffff"), 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPolyline([QPointF(2.8, 7.2), QPointF(5.8, 10.2), QPointF(11.2, 3.8)])

        return (
            guardar_icono("arrow_up.png", dibujar_arriba),
            guardar_icono("arrow_down.png", dibujar_abajo),
            guardar_icono("check_white.png", dibujar_check),
        )

    def _aplicar_estilos_accesibles(self):
        _aplicar_tema_blanco_estatico()
        icon_up, icon_down, icon_check = self._generar_iconos_controles()
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #f1f5f9;
                color: #0f172a;
                font-family: "Segoe UI";
                font-size: 14px;
            }
            QScrollArea, QStackedWidget, QSplitter {
                background-color: #f1f5f9;
                border: none;
            }
            QGroupBox {
                background-color: #ffffff;
                font-size: 15px;
                font-weight: bold;
                border: 1px solid #cbd5e1;
                border-radius: 8px;
                margin-top: 14px;
                padding: 16px 12px 12px 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 2px 8px;
                color: #1e293b;
                background-color: #ffffff;
                border-radius: 4px;
            }
            QLabel, QCheckBox, QRadioButton {
                background-color: transparent;
                color: #0f172a;
            }
            QCheckBox {
                spacing: 8px;
                padding: 4px 2px;
                font-size: 14px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #64748b;
                border-radius: 4px;
                background-color: #ffffff;
            }
            QCheckBox::indicator:hover {
                border: 2px solid #2563eb;
                background-color: #eff6ff;
            }
            QCheckBox::indicator:checked {
                border: 2px solid #1d4ed8;
                background-color: #2563eb;
                image: url("__ICON_CHECK__");
            }
            QCheckBox::indicator:disabled {
                border: 2px solid #cbd5e1;
                background-color: #f1f5f9;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                min-height: 32px;
                padding: 3px 10px;
                font-size: 14px;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #2563eb;
            }
            QComboBox {
                padding-right: 30px;
            }
            QComboBox::drop-down {
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 28px;
                border-left: 1px solid #cbd5e1;
                border-top-right-radius: 6px;
                border-bottom-right-radius: 6px;
                background-color: #f8fafc;
            }
            QComboBox::drop-down:hover {
                background-color: #e2e8f0;
            }
            QComboBox::down-arrow {
                image: url("__ICON_DOWN__");
                width: 12px;
                height: 12px;
            }
            QSpinBox, QDoubleSpinBox {
                padding-right: 28px;
            }
            QSpinBox::up-button, QDoubleSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 26px;
                border-left: 1px solid #cbd5e1;
                border-bottom: 1px solid #e2e8f0;
                border-top-right-radius: 6px;
                background-color: #f8fafc;
            }
            QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover {
                background-color: #e2e8f0;
            }
            QSpinBox::up-button:pressed, QDoubleSpinBox::up-button:pressed {
                background-color: #cbd5e1;
            }
            QSpinBox::down-button, QDoubleSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 26px;
                border-left: 1px solid #cbd5e1;
                border-bottom-right-radius: 6px;
                background-color: #f8fafc;
            }
            QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {
                background-color: #e2e8f0;
            }
            QSpinBox::down-button:pressed, QDoubleSpinBox::down-button:pressed {
                background-color: #cbd5e1;
            }
            QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {
                image: url("__ICON_UP__");
                width: 12px;
                height: 12px;
            }
            QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {
                image: url("__ICON_DOWN__");
                width: 12px;
                height: 12px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
            }
            QPushButton {
                background-color: #ffffff;
                color: #1e293b;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                min-height: 34px;
                padding: 6px 15px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #f8fafc;
                border-color: #94a3b8;
            }
            QPushButton:pressed {
                background-color: #e2e8f0;
            }
            QPushButton:disabled {
                background-color: #f8fafc;
                color: #94a3b8;
                border-color: #e2e8f0;
            }
            QTabWidget::pane {
                background-color: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
            }
            QTabBar::tab {
                background-color: #e2e8f0;
                color: #475569;
                border: 1px solid #cbd5e1;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 9px 18px;
                margin-right: 3px;
            }
            QTabBar::tab:hover {
                background-color: #f1f5f9;
                color: #1e293b;
            }
            QTabBar::tab:selected {
                background-color: #ffffff;
                color: #1d4ed8;
                border-top: 3px solid #2563eb;
            }
            QTextEdit {
                background-color: #ffffff;
                color: #0f172a;
                border: none;
                padding: 10px;
                font-family: "Consolas", "Segoe UI";
                font-size: 14px;
                line-height: 1.4;
            }
        """.replace("__ICON_UP__", icon_up).replace("__ICON_DOWN__", icon_down).replace("__ICON_CHECK__", icon_check))

    def _construir_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout_principal = QVBoxLayout(central)

        # Barra superior
        barra_top = QHBoxLayout()
        lbl_titulo = QLabel("Configuración de Consulta e Inferencia")
        lbl_titulo.setStyleSheet("font-size: 19px; font-weight: bold; color: #0f172a;")
        barra_top.addWidget(lbl_titulo)
        barra_top.addStretch()
        for txt, fn in [
            ("Cargar Caso 1 (15 años)", self.cargar_caso_base),
            ("Cargar Caso 4 (Sin fecha)", self.cargar_caso_sin_fecha),
            ("Limpiar", self.limpiar_formulario),
        ]:
            b = QPushButton(txt)
            b.clicked.connect(fn)
            barra_top.addWidget(b)
        layout_principal.addLayout(barra_top)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout_principal.addWidget(splitter)

        # ── Panel izquierdo (asistente por pasos) ──
        panel_izq = QWidget()
        layout_izq = QVBoxLayout(panel_izq)

        self.lbl_paso = QLabel(self.TITULOS_PASOS[0])
        self.lbl_paso.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #1d4ed8; "
            "background: #eff6ff; border: 1px solid #bfdbfe; "
            "border-radius: 6px; padding: 8px 12px;"
        )
        layout_izq.addWidget(self.lbl_paso)

        self.stack_pasos = QStackedWidget()
        layout_izq.addWidget(self.stack_pasos)

        def envolver_scroll(widget):
            sc = QScrollArea()
            sc.setWidgetResizable(True)
            cont = QWidget()
            lay = QVBoxLayout(cont)
            lay.addWidget(widget)
            lay.addStretch()
            sc.setWidget(cont)
            return sc

        # ── Paso 1: Evento y disponibilidad ──
        grp_evento = QGroupBox("1. Evento y Disponibilidad")
        lay_ev = QFormLayout(grp_evento)
        lay_ev.setVerticalSpacing(12)

        self.cmb_tipo_evento = QComboBox()
        self.cmb_tipo_evento.addItems([
            "fiesta_15", "fiesta_18", "egresados",
            "casamiento", "cumple_adulto", "cumple_infantil",
        ])

        self.txt_fecha = QLineEdit("2027-07-15")
        self.txt_fecha.setPlaceholderText("Ej: 2027-07-15, 2027/07/15, 15/07/2027 o 15-07-2027")
        self.txt_fecha.textChanged.connect(self._actualizar_mes_inferido)

        self.lbl_mes_inferido = QLabel("julio")
        self.lbl_mes_inferido.setStyleSheet(
            "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
            "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
        )

        self.spn_invitados = QSpinBox()
        self.spn_invitados.setRange(0, 5000)
        self.spn_invitados.setValue(200)

        self.spn_presupuesto = QDoubleSpinBox()
        self.spn_presupuesto.setRange(0, 1_000_000_000)
        self.spn_presupuesto.setDecimals(0)
        self.spn_presupuesto.setSingleStep(50000)
        self.spn_presupuesto.setValue(2500000)
        self.spn_presupuesto.setPrefix("$ ")

        self.cmb_disp_fecha = QComboBox()
        self.cmb_disp_fecha.addItem("0 confirmados (Disponible)", 0)
        self.cmb_disp_fecha.addItem("1 confirmado (Disponible)", 1)
        self.cmb_disp_fecha.addItem("2 confirmados (No disponible)", 2)

        lay_ev.addRow("Tipo de evento:", self.cmb_tipo_evento)
        lay_ev.addRow("Fecha (AAAA-MM-DD / DD-MM-AAAA):", self.txt_fecha)
        lay_ev.addRow("Mes inferido:", self.lbl_mes_inferido)
        lay_ev.addRow("Cantidad de invitados:", self.spn_invitados)
        lay_ev.addRow("Presupuesto disponible ($):", self.spn_presupuesto)
        lay_ev.addRow("Eventos en la fecha:", self.cmb_disp_fecha)
        self.stack_pasos.addWidget(envolver_scroll(grp_evento))

        # ── Paso 2: Menú, Restricciones y Bebidas (juntos, sin botón Continuar) ──
        grp_paso2 = QGroupBox("2. Comida (Menú y Restricciones) y Bebidas")
        lay_p2 = QFormLayout(grp_paso2)
        lay_p2.setVerticalSpacing(10)

        self.chk_srv_comida = QCheckBox("Servicio de comida")
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas = QCheckBox("Servicio de bebidas")
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo = QCheckBox("Servicio completo")
        self.chk_srv_completo.toggled.connect(self._on_servicio_completo_toggled)

        self.cmb_modalidad_menu = QComboBox()
        self.cmb_modalidad_menu.addItems(["unificado", "diferenciado"])
        self.cmb_modalidad_menu.currentTextChanged.connect(self._actualizar_campos_diferenciados)

        self.spn_inv_ninos = QSpinBox()
        self.spn_inv_ninos.setRange(0, 5000)
        self.spn_inv_ninos.setValue(40)
        self.lbl_inv_ninos = QLabel("Invitados niños (menú lunch):")

        self.spn_inv_adultos = QSpinBox()
        self.spn_inv_adultos.setRange(0, 5000)
        self.spn_inv_adultos.setValue(160)
        self.lbl_inv_adultos = QLabel("Invitados adultos (menú cena_almuerzo):")

        self.cmb_menu_especial = QComboBox()
        self.cmb_menu_especial.addItems(self.MENUS_ESPECIALES_CENA)

        self.txt_plato_solicitado = QLineEdit()
        self.txt_plato_solicitado.setPlaceholderText("Ej: Pollo dorado, Napolitana, etc. (opcional)")

        self.chk_vegana = QCheckBox("Vegana")
        self.chk_vegetariana = QCheckBox("Vegetariana")
        self.chk_celiaquia = QCheckBox("Celiaquía (Sin TACC)")
        self.chk_lactosa = QCheckBox("Intolerancia a la lactosa")

        self.cmb_mod_bebidas = QComboBox()
        self.cmb_mod_bebidas.addItems(["libre", "por_cantidad"])

        self.cmb_pref_bebidas = QComboBox()
        self.cmb_pref_bebidas.addItems([
            "Sin preferencias particulares",
            "Con alcohol",
            "Solo gaseosas, agua y jugos",
        ])

        lay_p2.addRow(self.chk_srv_comida)
        lay_p2.addRow(self.chk_srv_bebidas)
        lay_p2.addRow(self.chk_srv_completo)
        lay_p2.addRow("Modalidad de menú:", self.cmb_modalidad_menu)
        lay_p2.addRow(self.lbl_inv_ninos, self.spn_inv_ninos)
        lay_p2.addRow(self.lbl_inv_adultos, self.spn_inv_adultos)
        lay_p2.addRow("Menú especial:", self.cmb_menu_especial)
        lay_p2.addRow("Plato solicitado:", self.txt_plato_solicitado)
        lay_p2.addRow("Restricciones:", self.chk_vegana)
        lay_p2.addRow("", self.chk_vegetariana)
        lay_p2.addRow("", self.chk_celiaquia)
        lay_p2.addRow("", self.chk_lactosa)
        lay_p2.addRow("Modalidad bebidas:", self.cmb_mod_bebidas)
        lay_p2.addRow("Preferencia bebidas:", self.cmb_pref_bebidas)
        self.stack_pasos.addWidget(envolver_scroll(grp_paso2))

        # ── Paso 3: Aceptar o Rechazar Propuesta ──
        self._widget_paso3 = self._crear_paso3()
        self.stack_pasos.addWidget(envolver_scroll(self._widget_paso3))

        # ── Paso 4: Contratación ──
        self._widget_paso4 = self._crear_paso4()
        self.stack_pasos.addWidget(envolver_scroll(self._widget_paso4))

        # Barra de navegación
        nav_pasos = QHBoxLayout()
        self.btn_anterior = QPushButton("← Anterior")
        self.btn_anterior.clicked.connect(self.paso_anterior)
        nav_pasos.addWidget(self.btn_anterior)
        nav_pasos.addStretch()

        # Botón Continuar solo en Paso 1 (en Paso 2 se va al Paso 3 al ejecutar inferencia)
        self.btn_continuar = QPushButton("Continuar →")
        self.btn_continuar.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                background-color: #2563eb;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
            QPushButton:pressed { background-color: #1e40af; }
        """)
        self.btn_continuar.clicked.connect(self.paso_siguiente)
        nav_pasos.addWidget(self.btn_continuar)

        self.btn_evaluar = QPushButton("Ejecutar Inferencia")
        self.btn_evaluar.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                background-color: #059669;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
            }
            QPushButton:hover { background-color: #047857; }
            QPushButton:pressed { background-color: #065f46; }
        """)
        self.btn_evaluar.clicked.connect(self.iniciar_inferencia_animada)
        nav_pasos.addWidget(self.btn_evaluar)

        layout_izq.addLayout(nav_pasos)
        splitter.addWidget(panel_izq)

        # ── Panel derecho (resultados y trazabilidad) ──
        self.tabs = QTabWidget()
        self.txt_resumen = QTextEdit()
        self.txt_resumen.setReadOnly(True)
        self.txt_reglas_disparadas = QTextBrowser()
        self.txt_reglas_disparadas.setOpenExternalLinks(False)
        self.txt_reglas_disparadas.setStyleSheet("background-color: #ffffff; color: #0f172a; padding: 12px;")

        self.tabs.addTab(self.txt_resumen, "Resumen de Propuesta")
        self.tabs.addTab(self.txt_reglas_disparadas, "Reglas Disparadas")
        splitter.addWidget(self.tabs)
        splitter.setSizes([560, 820])

        self._actualizar_campos_diferenciados(self.cmb_modalidad_menu.currentText())
        self.ir_a_paso(0)

    def _crear_paso3(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(14)

        grp_conf = QGroupBox("3. Decisión sobre la Propuesta")
        lay_conf = QVBoxLayout(grp_conf)
        lay_conf.setSpacing(10)

        self.lbl_instruccion_p3 = QLabel(
            "Elegí si aceptás la propuesta (pasa al Paso 4) "
            "o si la rechazás para modificar componentes y bebidas."
        )
        self.lbl_instruccion_p3.setWordWrap(True)
        self.lbl_instruccion_p3.setStyleSheet("color: #0f172a; font-weight: bold;")
        lay_conf.addWidget(self.lbl_instruccion_p3)

        self._grp_decision_p3 = QButtonGroup(self)
        self._grp_decision_p3.setExclusive(True)

        self.rb_aceptar_p3 = QPushButton("✓  Aceptar propuesta")
        self.rb_aceptar_p3.setCheckable(True)
        self.rb_aceptar_p3.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rb_aceptar_p3.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #334155;
                border: 1px solid #cbd5e1;
                border-top-left-radius: 6px;
                border-bottom-left-radius: 6px;
                border-top-right-radius: 0px;
                border-bottom-right-radius: 0px;
                padding: 8px 14px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #16a34a;
                color: #ffffff;
                border-color: #15803d;
            }
            QPushButton[apilado="true"] { border-radius: 6px; }
        """)

        self.rb_rechazar_p3 = QPushButton("✕  Rechazar y modificar")
        self.rb_rechazar_p3.setCheckable(True)
        self.rb_rechazar_p3.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rb_rechazar_p3.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #334155;
                border: 1px solid #cbd5e1;
                border-left: none;
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
                border-top-right-radius: 6px;
                border-bottom-right-radius: 6px;
                padding: 8px 14px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #dc2626;
                color: #ffffff;
                border-color: #b91c1c;
            }
            QPushButton[apilado="true"] { border-radius: 6px; border-left: 1px solid #cbd5e1; }
        """)

        self._grp_decision_p3.addButton(self.rb_aceptar_p3)
        self._grp_decision_p3.addButton(self.rb_rechazar_p3)
        self.rb_aceptar_p3.toggled.connect(self._on_decision_propuesta_cambiada)
        self.rb_rechazar_p3.toggled.connect(self._on_rechazo_toggled)
        lay_conf.addWidget(_FilaBotonesAdaptable([self.rb_aceptar_p3, self.rb_rechazar_p3]))
        lay.addWidget(grp_conf)

        # Panel de modificación cuando se rechaza
        self.grp_modificacion = QGroupBox("Modificar propuesta (Rechazo)")
        lay_mod = QFormLayout(self.grp_modificacion)
        lay_mod.setVerticalSpacing(10)
        lay_mod.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        lay_mod.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)

        self.lbl_aviso_modif = QLabel(
            "Elegí nuevas opciones o '— Quitar componente —'. Al confirmar, se re-ejecutará "
            "la inferencia respetando y protegiendo tus cambios."
        )
        self.lbl_aviso_modif.setWordWrap(True)
        self.lbl_aviso_modif.setStyleSheet(
            "color: #92400e; background: #fef3c7; border: 1px solid #fcd34d; "
            "border-radius: 4px; padding: 6px 10px; font-weight: normal;"
        )
        lay_mod.addRow(self.lbl_aviso_modif)

        self._cmb_componentes: dict[str, QComboBox] = {}
        for etiqueta in [
            "Recepción", "Entrada", "Plato Principal",
            "Postre", "Mesa Dulce", "Pata Flambeada",
        ]:
            cmb = _ComboAdaptable()
            cmb.addItem("(ejecutar inferencia primero)")
            self._cmb_componentes[etiqueta] = cmb
            lay_mod.addRow(f"{etiqueta}:", cmb)

        # Bebidas multi-opción con checkboxes poblados únicamente desde el motor
        grp_beb_multi = QGroupBox("Bebidas (selección múltiple)")
        grp_beb_multi.setStyleSheet(
            "QGroupBox { font-size: 14px; font-weight: bold; margin-top: 6px; padding-top: 10px; }"
        )
        self._lay_bebidas_multi = QVBoxLayout(grp_beb_multi)
        self._chk_bebidas_multi: list[QCheckBox] = []
        self._poblar_checkboxes_bebidas([])
        lay_mod.addRow(grp_beb_multi)

        self.btn_aplicar_cambios = QPushButton("Confirmar actualización y re-inferir")
        self.btn_aplicar_cambios.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                background-color: #d97706;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
            }
            QPushButton:hover { background-color: #b45309; }
            QPushButton:pressed { background-color: #92400e; }
        """)
        self.btn_aplicar_cambios.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.btn_aplicar_cambios.clicked.connect(self.confirmar_actualizacion_y_reinferir)
        lay_mod.addRow(self.btn_aplicar_cambios)

        self.grp_modificacion.setVisible(False)  # se despliega recién al rechazar la propuesta
        lay.addWidget(self.grp_modificacion)
        return w

    def _crear_paso4(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(14)

        grp_contr = QGroupBox("4. Contratación")
        lay_contr = QFormLayout(grp_contr)
        lay_contr.setVerticalSpacing(12)

        self.lbl_estado_acepta_p4 = QLabel("Propuesta ACEPTADA por el cliente")
        self.lbl_estado_acepta_p4.setStyleSheet(
            "color: #166534; background: #dcfce7; border: 1px solid #86efac; "
            "border-radius: 4px; padding: 6px 10px; font-weight: bold;"
        )

        self.chk_congelar = QCheckBox("Congelamiento de precio acordado")
        self.cmb_estado_pago = QComboBox()
        self.cmb_estado_pago.addItem("pendiente", "pendiente")
        self.cmb_estado_pago.addItem("confirmado", "pago_confirmado")
        self.cmb_estado_pago.addItem("seña abonada", "adelanto_realizado")

        self.lbl_dias_antes = QLabel("—")
        self.lbl_dias_antes.setStyleSheet(
            "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
            "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
        )

        self.btn_confirmar_contratacion = QPushButton("Confirmar contratación")
        self.btn_confirmar_contratacion.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                background-color: #0f766e;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
            }
            QPushButton:hover { background-color: #115e59; }
            QPushButton:pressed { background-color: #134e4a; }
        """)
        self.btn_confirmar_contratacion.clicked.connect(self.aplicar_contratacion_paso4)

        lay_contr.addRow(self.lbl_estado_acepta_p4)
        lay_contr.addRow(self.chk_congelar)
        lay_contr.addRow("Estado de pago:", self.cmb_estado_pago)
        lay_contr.addRow("Días antes del evento:", self.lbl_dias_antes)
        lay_contr.addRow(self.btn_confirmar_contratacion)
        lay.addWidget(grp_contr)

        return w

    def _poblar_checkboxes_bebidas(self, opciones: list[str], marcadas: set[str] | None = None):
        marcadas = {m.strip().lower() for m in (marcadas or set()) if m.strip()}
        while self._lay_bebidas_multi.count():
            item = self._lay_bebidas_multi.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self._chk_bebidas_multi.clear()

        vistas: set[str] = set()
        opciones_limpias: list[str] = []
        for op in opciones:
            texto = op.strip()
            clave = texto.lower()
            if not clave or clave in vistas:
                continue
            vistas.add(clave)
            opciones_limpias.append(texto)

        if not opciones_limpias:
            chk_vacio = _CheckBoxAdaptable("(sin bebidas deducidas por el motor)")
            chk_vacio.setEnabled(False)
            self._lay_bebidas_multi.addWidget(chk_vacio)
            return

        for texto in opciones_limpias:
            chk = _CheckBoxAdaptable(texto)
            chk.setChecked(texto.lower() in marcadas)
            self._chk_bebidas_multi.append(chk)
            self._lay_bebidas_multi.addWidget(chk)

    def _on_decision_propuesta_cambiada(self, acepta_marcado: bool):
        """Se llama al (des)marcar 'Aceptar'. Solo actúa al marcarlo; el rechazo lo maneja _on_rechazo_toggled."""
        if acepta_marcado:
            self.grp_modificacion.setVisible(False)
            self._aplicar_aceptacion_en_motores(acepta=True)
            self.ir_a_paso(3)

    def _on_rechazo_toggled(self, rechazo_marcado: bool):
        """Al rechazar la propuesta recién se despliega el panel de componentes a modificar."""
        if rechazo_marcado:
            self.grp_modificacion.setVisible(True)
            self._aplicar_aceptacion_en_motores(acepta=False)

    def _resetear_decision_p3(self):
        """Deja 'Aceptar' y 'Rechazar' sin seleccionar (ambos grises) y oculta el panel de modificación."""
        self._grp_decision_p3.setExclusive(False)
        self.rb_aceptar_p3.setChecked(False)
        self.rb_rechazar_p3.setChecked(False)
        self._grp_decision_p3.setExclusive(True)
        self.grp_modificacion.setVisible(False)

    def _on_servicio_completo_toggled(self, checked: bool):
        if checked:
            self.chk_srv_comida.setChecked(True)
            self.chk_srv_bebidas.setChecked(True)

    def _actualizar_campos_diferenciados(self, modalidad: str):
        es_dif = (modalidad == "diferenciado")
        self.lbl_inv_ninos.setVisible(es_dif)
        self.spn_inv_ninos.setVisible(es_dif)
        self.lbl_inv_adultos.setVisible(es_dif)
        self.spn_inv_adultos.setVisible(es_dif)

        self.cmb_menu_especial.blockSignals(True)
        self.cmb_menu_especial.clear()
        if es_dif:
            self.cmb_menu_especial.addItems(self.MENUS_ESPECIALES_LUNCH)
        else:
            self.cmb_menu_especial.addItems(self.MENUS_ESPECIALES_CENA)
        self.cmb_menu_especial.blockSignals(False)

    def _actualizar_desplegables_modificacion(self, hechos):
        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        OPCION_QUITAR = "— Quitar componente —"
        mapa = {
            "Recepción": (RecepcionSeleccionada, "recepcion"),
            "Entrada": (EntradaSeleccionada, "entrada"),
            "Plato Principal": (PlatoPrincipalSeleccionado, "plato_principal"),
            "Postre": (PostreSeleccionado, "postre"),
            "Mesa Dulce": (MesaDulceSeleccionada, "mitad_de_fiesta"),
            "Pata Flambeada": (PataFlambeadaSeleccionada, "mitad_de_fiesta"),
        }

        opciones_deducidas: dict[str, list[str]] = {}
        for h in hechos:
            if isinstance(h, OpcionesMenuDeducidas):
                cat = h.get("categoria", "")
                ops = [o.strip() for o in (h.get("opciones") or "").split(",") if o.strip()]
                opciones_deducidas.setdefault(cat, []).extend(ops)

        for etiqueta, (clase_sel, cat_csv) in mapa.items():
            cmb = self._cmb_componentes[etiqueta]
            cmb.blockSignals(True)
            cmb.clear()

            sel = obtener(clase_sel)
            actual = sel[0].get("descripcion", "") if sel else ""

            if etiqueta in ("Mesa Dulce", "Pata Flambeada"):
                todos = (
                    opciones_deducidas.get("mitad_de_fiesta", [])
                    + opciones_deducidas.get("final_de_fiesta", [])
                )
                if etiqueta == "Pata Flambeada":
                    opciones = [o for o in todos if "pata" in o.lower()] or todos
                else:
                    opciones = [o for o in todos if "pata" not in o.lower()] or todos
            elif etiqueta in ("Entrada", "Plato Principal"):
                opciones = opciones_deducidas.get(cat_csv, []) + opciones_deducidas.get("lunch", [])
            else:
                opciones = opciones_deducidas.get(cat_csv, [])

            vistas: set[str] = set()
            opciones_unicas: list[str] = []
            for o in opciones:
                clave = o.lower().strip()
                if clave and clave not in vistas:
                    vistas.add(clave)
                    opciones_unicas.append(o)

            if actual and actual.lower().strip() not in vistas:
                opciones_unicas.insert(0, actual)

            if not opciones_unicas:
                opciones_unicas = ["(sin opciones disponibles)"]

            cmb.addItems(opciones_unicas)
            cmb.addItem(OPCION_QUITAR)

            if etiqueta in self._quitar_componentes or not sel:
                idx_quitar = cmb.findText(OPCION_QUITAR)
                if idx_quitar >= 0:
                    cmb.setCurrentIndex(idx_quitar)
            elif etiqueta in self._overrides_componentes:
                idx_ov = cmb.findText(self._overrides_componentes[etiqueta])
                if idx_ov >= 0:
                    cmb.setCurrentIndex(idx_ov)
            else:
                idx = cmb.findText(actual)
                if idx >= 0:
                    cmb.setCurrentIndex(idx)

            cmb.blockSignals(False)

        # Poblar checkboxes de bebidas únicamente desde OpcionesMenuDeducidas y selección explícita
        ops_beb: list[str] = list(opciones_deducidas.get("bebida", []))
        bebidas_de_hechos: list[str] = []
        frases_ignorar = (
            "bebidas acordes al evento",
            "no solicitado",
            "excluir todas las bebidas alcoholicas",
            "bebidas alcoholicas servidas",
            "considerar vino",
            "considerar preferencia",
        )
        for b in obtener(BebidasSeleccionadas):
            det = (b.get("detalle") or "").strip()
            det_lower = det.lower()
            if not det or any(f in det_lower for f in frases_ignorar):
                continue
            if ":" in det and (
                det_lower.startswith("opciones catálogo")
                or det_lower.startswith("bebidas elegidas por el cliente")
            ):
                det = det.split(":", 1)[1].strip()
            for part in det.split(","):
                p = (
                    part.replace("(elegido por el cliente)", "")
                    .replace("(selección múltiple protegida)", "")
                    .strip()
                )
                if p and not any(f in p.lower() for f in frases_ignorar):
                    bebidas_de_hechos.append(p)
                    if p not in ops_beb:
                        ops_beb.append(p)

        marcadas = set(self._bebidas_seleccionadas) or set(bebidas_de_hechos)
        self._poblar_checkboxes_bebidas(ops_beb, marcadas)

    # ── Fechas y días inferidos ──────────────────────────────

    def _parsear_fecha(self, fecha_texto: str) -> date | None:
        texto = fecha_texto.strip()
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                return datetime.strptime(texto, fmt).date()
            except ValueError:
                continue
        return None

    def _inferir_mes_desde_fecha(self, fecha_texto: str) -> str | None:
        dt = self._parsear_fecha(fecha_texto)
        return self.MESES[dt.month - 1] if dt else None

    def _dias_hasta_evento(self) -> int:
        dt = self._parsear_fecha(self.txt_fecha.text())
        if not dt:
            return 0
        return max(0, (dt - date.today()).days)

    def _actualizar_dias_hasta_evento(self, fecha_texto: str):
        dt = self._parsear_fecha(fecha_texto)
        if not dt:
            self.lbl_dias_antes.setText("—")
            return
        dias = (dt - date.today()).days
        if dias >= 0:
            self.lbl_dias_antes.setText(f"{dias} días")
        else:
            self.lbl_dias_antes.setText(f"Fecha pasada ({abs(dias)} días atrás)")

    def _actualizar_mes_inferido(self, fecha_texto: str):
        mes = self._inferir_mes_desde_fecha(fecha_texto)
        if mes:
            self.lbl_mes_inferido.setText(mes)
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
                "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
            )
            self._actualizar_dias_hasta_evento(fecha_texto)
        else:
            self.lbl_mes_inferido.setText("Fecha inválida (use AAAA-MM-DD, AAAA/MM/DD, DD/MM/AAAA o DD-MM-AAAA)")
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #b91c1c; background: #fef2f2; "
                "border: 1px solid #fecaca; border-radius: 4px; padding: 4px 10px;"
            )

    # ── Navegación del asistente ─────────────────────────────

    def ir_a_paso(self, indice: int):
        indice = max(0, min(indice, 3))
        self.stack_pasos.setCurrentIndex(indice)
        self.lbl_paso.setText(self.TITULOS_PASOS[indice])
        self.btn_anterior.setEnabled(indice > 0)
        # Botón Continuar solo en Paso 1 (en Paso 2 se va al Paso 3 al ejecutar inferencia)
        self.btn_continuar.setVisible(indice == 0)
        self.btn_evaluar.setVisible(indice == 1)
        if indice == 3:
            self._actualizar_dias_hasta_evento(self.txt_fecha.text())

    def paso_anterior(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() - 1)

    def paso_siguiente(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() + 1)

    # ── Animación de inferencia ──────────────────────────────

    def iniciar_inferencia_animada(self):
        self.btn_evaluar.setEnabled(False)
        self.btn_evaluar.setText("⏳ Ejecutando inferencia...")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background-color: #0284c7; color: #ffffff; border: none; border-radius: 6px; padding: 8px 18px;"
        )
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #0284c7; border-radius: 6px; }")
        QTimer.singleShot(280, self._completar_inferencia_animada)

    def _completar_inferencia_animada(self):
        self.ejecutar_inferencia(ir_paso3=True)
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #059669; border-radius: 6px; }")
        self.btn_evaluar.setText("✓ Inferencia actualizada")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background-color: #047857; color: #ffffff; border: none; border-radius: 6px; padding: 8px 18px;"
        )
        QTimer.singleShot(700, self._restaurar_boton_inferencia)

    def _restaurar_boton_inferencia(self):
        self.tabs.setStyleSheet("")
        self.btn_evaluar.setText("Ejecutar Inferencia")
        self.btn_evaluar.setStyleSheet("""
            QPushButton {
                font-weight: bold;
                background-color: #059669;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
            }
            QPushButton:hover { background-color: #047857; }
            QPushButton:pressed { background-color: #065f46; }
        """)
        self.btn_evaluar.setEnabled(True)

    # ── Casos predefinidos ───────────────────────────────────

    def _resetear_protecciones_usuario(self):
        self._overrides_componentes.clear()
        self._quitar_componentes.clear()
        self._bebidas_seleccionadas.clear()
        self._nro_reinferencia = 0

    def cargar_caso_base(self):
        self._resetear_protecciones_usuario()
        self.cmb_tipo_evento.setCurrentText("fiesta_15")
        self.txt_fecha.setText("2027-07-15")
        self.spn_invitados.setValue(200)
        self.spn_inv_ninos.setValue(40)
        self.spn_inv_adultos.setValue(160)
        self.spn_presupuesto.setValue(2500000)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo.setChecked(True)
        self.cmb_modalidad_menu.setCurrentText("unificado")
        self.cmb_menu_especial.setCurrentIndex(0)
        self.txt_plato_solicitado.clear()
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(True)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(True)
        self.cmb_mod_bebidas.setCurrentText("libre")
        self.cmb_pref_bebidas.setCurrentIndex(0)
        self._resetear_decision_p3()
        self.chk_congelar.setChecked(False)
        self.cmb_estado_pago.setCurrentIndex(0)
        self._poblar_checkboxes_bebidas([])
        self.ir_a_paso(0)

    def cargar_caso_sin_fecha(self):
        self.cargar_caso_base()
        self.cmb_tipo_evento.setCurrentText("cumple_adulto")
        self.txt_fecha.setText("2027-10-12")
        self.spn_invitados.setValue(80)
        self.spn_presupuesto.setValue(2500000)
        self.cmb_disp_fecha.setCurrentIndex(2)

    def limpiar_formulario(self):
        self._resetear_protecciones_usuario()
        self._ultimo_motor = None
        self._motor_ninos = None
        self._motor_adultos = None
        self._es_diferenciado_activo = False

        self.cmb_tipo_evento.setCurrentIndex(0)
        self.txt_fecha.clear()
        self.lbl_dias_antes.setText("—")
        self.spn_invitados.setValue(0)
        self.spn_inv_ninos.setValue(0)
        self.spn_inv_adultos.setValue(0)
        self.spn_presupuesto.setValue(0)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(False)
        self.chk_srv_completo.setChecked(False)
        self.cmb_modalidad_menu.setCurrentIndex(0)
        self.cmb_menu_especial.setCurrentIndex(0)
        self.txt_plato_solicitado.clear()
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(False)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(False)
        self.cmb_mod_bebidas.setCurrentIndex(0)
        self.cmb_pref_bebidas.setCurrentIndex(0)

        self._resetear_decision_p3()
        for cmb in self._cmb_componentes.values():
            cmb.blockSignals(True)
            cmb.clear()
            cmb.blockSignals(False)
        self._poblar_checkboxes_bebidas([])

        self.chk_congelar.setChecked(False)
        self.cmb_estado_pago.setCurrentIndex(0)

        self.txt_resumen.clear()
        self.txt_reglas_disparadas.clear()
        self.tabs.setCurrentIndex(0)
        self.ir_a_paso(0)

    # ── Ejecución y protección de cambios del motor ───────────

    def _construir_y_correr_motor(
        self,
        tipo_evento: str,
        fecha_texto: str,
        mes_inferido: str,
        invitados: int,
        presupuesto: float | None = None,
        propuesta_forzada: str | None = None,
    ) -> MotorMenu:
        menu_esp_sel = self.cmb_menu_especial.currentText()
        if menu_esp_sel == "Sin preferencia":
            menu_esp_sel = ""

        motor = MotorMenu()
        motor.reset()

        motor.declare(Evento(
            tipo=tipo_evento,
            fecha=fecha_texto,
            mes=mes_inferido,
            invitados=invitados,
            dias_antes_evento=self._dias_hasta_evento(),
        ))
        motor.declare(DisponibilidadFecha(
            eventos_confirmados=self.cmb_disp_fecha.currentData()
        ))
        motor.declare(SolicitudServicios(
            servicio_comida=self.chk_srv_comida.isChecked(),
            servicio_bebidas=self.chk_srv_bebidas.isChecked(),
            servicio_completo=self.chk_srv_completo.isChecked(),
        ))
        motor.declare(ModalidadMenu(modalidad=self.cmb_modalidad_menu.currentText()))

        if self.chk_vegana.isChecked():
            motor.declare(RestriccionAlimentaria(tipo="vegana"))
        if self.chk_vegetariana.isChecked():
            motor.declare(RestriccionAlimentaria(tipo="vegetariana"))
        if self.chk_celiaquia.isChecked():
            motor.declare(RestriccionAlimentaria(tipo="celiaquia"))
        if self.chk_lactosa.isChecked():
            motor.declare(RestriccionAlimentaria(tipo="lactosa"))

        motor.declare(PreferenciasGastronomicas(
            preferencias="",
            plato_solicitado=self.txt_plato_solicitado.text().strip(),
            menu_especial=menu_esp_sel,
        ))
        motor.declare(PedidoBebidas(
            modalidad=self.cmb_mod_bebidas.currentText(),
            preferencia=self.cmb_pref_bebidas.currentText(),
        ))
        if propuesta_forzada:
            motor.declare(PropuestaCateringSeleccionada(
                propuesta=propuesta_forzada,
                motivo=f"menú diferenciado ({propuesta_forzada})",
            ))

        disponible = float(self.spn_presupuesto.value()) if presupuesto is None else float(presupuesto)
        motor.declare(PresupuestoCliente(disponible=disponible))
        motor.run()

        # Reaplicar y proteger modificaciones explícitas del usuario tras la inferencia
        self._aplicar_protecciones_a_motor(motor, max(1, invitados))
        return motor

    def _aplicar_protecciones_a_motor(self, motor: MotorMenu, invitados: int):
        """Protege únicamente componentes quitados explícitamente por el usuario al re-inferir desde el Paso 2.
        Los reemplazos de comida y bebidas los realizan las reglas R33e/R33f en el Paso 3."""
        mapa_clases = {
            "Recepción": RecepcionSeleccionada,
            "Entrada": EntradaSeleccionada,
            "Plato Principal": PlatoPrincipalSeleccionado,
            "Postre": PostreSeleccionado,
            "Mesa Dulce": MesaDulceSeleccionada,
            "Pata Flambeada": PataFlambeadaSeleccionada,
        }

        hubo_cambios = False
        srv_comida_activo = self.chk_srv_comida.isChecked()

        # Componentes quitados explícitamente por el usuario (R33f solo reemplaza, no quita)
        if srv_comida_activo:
            for etiqueta in list(self._quitar_componentes):
                cls_fact = mapa_clases.get(etiqueta)
                if not cls_fact:
                    continue
                for h in list(motor.facts.values()):
                    if isinstance(h, cls_fact):
                        motor.retract(h)
                        hubo_cambios = True

        if hubo_cambios:
            total_comida = 0.0
            for cls_c in mapa_clases.values():
                for fc in motor.facts.values():
                    if isinstance(fc, cls_c):
                        total_comida += float(fc.get("costo") or 0)

            for f_cc in list(motor.facts.values()):
                if isinstance(f_cc, CostoTotalComida):
                    motor.modify(f_cc, importe=total_comida)

            costo_beb = next(
                (float(f.get("importe") or 0) for f in motor.facts.values() if isinstance(f, CostoBebidas)),
                0.0,
            )
            total_est = total_comida + costo_beb
            for f_pt in list(motor.facts.values()):
                if isinstance(f_pt, PresupuestoTotalEstimado):
                    motor.modify(f_pt, importe=total_est)
            for f_pf in list(motor.facts.values()):
                if isinstance(f_pf, PropuestaFinal):
                    motor.modify(f_pf, presupuesto_menu=total_comida, presupuesto_total=total_est)

            mod_txt = "Componentes quitados por el cliente: " + ", ".join(
                f"sin {e}" for e in sorted(self._quitar_componentes)
            )
            motor.declare(AjustePresupuestario(modificaciones=mod_txt))

    def ejecutar_inferencia(self, ir_paso3: bool = False):
        fecha_texto = self.txt_fecha.text().strip()
        mes_inferido = self._inferir_mes_desde_fecha(fecha_texto)
        if not mes_inferido:
            QMessageBox.warning(
                self, "Fecha inválida",
                "Ingresá una fecha válida (AAAA-MM-DD, AAAA/MM/DD, DD/MM/AAAA o DD-MM-AAAA, p.ej. 2027-07-15 o 15/07/2027) para inferir el mes.",
            )
            return

        modalidad = self.cmb_modalidad_menu.currentText()
        tipo_evento = self.cmb_tipo_evento.currentText()
        inv_total = self.spn_invitados.value()
        self._resetear_protecciones_usuario()

        try:
            self._motor_ninos = None
            self._motor_adultos = None

            if modalidad == "diferenciado":
                inv_ninos = self.spn_inv_ninos.value()
                inv_adultos = self.spn_inv_adultos.value()
                if inv_ninos == 0 and inv_adultos == 0:
                    inv_ninos = inv_total // 2
                    inv_adultos = inv_total - inv_ninos

                pres_total = float(self.spn_presupuesto.value())
                tot_inv = max(1, inv_ninos + inv_adultos)
                pres_ninos = pres_total * (inv_ninos / tot_inv)
                pres_adultos = pres_total * (inv_adultos / tot_inv)

                self._es_diferenciado_activo = True
                self._motor_ninos = self._construir_y_correr_motor(
                    "cumple_infantil", fecha_texto, mes_inferido, inv_ninos,
                    presupuesto=pres_ninos, propuesta_forzada="lunch"
                )
                self._motor_adultos = self._construir_y_correr_motor(
                    "cumple_adulto", fecha_texto, mes_inferido, inv_adultos,
                    presupuesto=pres_adultos, propuesta_forzada="cena_almuerzo"
                )
                self._ultimo_motor = self._motor_adultos
                hechos = list(self._motor_adultos.facts.values())
                self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
                self._actualizar_desplegables_modificacion(hechos)
            else:
                self._es_diferenciado_activo = False
                motor = self._construir_y_correr_motor(tipo_evento, fecha_texto, mes_inferido, inv_total)
                self._ultimo_motor = motor
                hechos = list(motor.facts.values())
                self._mostrar_resultados(motor, hechos)
                self._actualizar_desplegables_modificacion(hechos)

            if ir_paso3:
                self._resetear_decision_p3()
                self.ir_a_paso(2)

        except Exception as exc:
            QMessageBox.critical(self, "Error al ejecutar el motor", str(exc))

    def _ejecutar_cambio_etiqueta_en_motor(self, motor: MotorMenu, etiqueta: str, opcion_elegida: str):
        """Dispara R33c -> R33e -> R33f (y R42 si corresponde) sobre un motor existente."""
        for f in list(motor.facts.values()):
            if isinstance(f, RespuestaCliente):
                motor.retract(f)
            elif isinstance(f, SolicitudCambioEtiqueta):
                motor.retract(f)
            elif isinstance(f, EstadoProceso) and f.get("propuesta_aceptada") is True:
                motor.retract(f)
        for pf in list(motor.facts.values()):
            if isinstance(pf, PropuestaFinal) and pf.get("aceptada") is True:
                motor.modify(pf, aceptada=False)

        motor.declare(RespuestaCliente(acepta=False))
        motor.declare(SolicitudCambioEtiqueta(etiqueta=etiqueta, opcion_elegida=""))
        motor.run()

        for f in list(motor.facts.values()):
            if isinstance(f, SolicitudCambioEtiqueta):
                motor.retract(f)
        motor.declare(SolicitudCambioEtiqueta(etiqueta=etiqueta, opcion_elegida=opcion_elegida))
        motor.run()

    def confirmar_actualizacion_y_reinferir(self):
        if not self._ultimo_motor:
            QMessageBox.information(self, "Sin propuesta", "Primero ejecutá la inferencia en el Paso 2.")
            return

        OPCION_QUITAR = "— Quitar componente —"
        mapa_clases = {
            "Recepción": RecepcionSeleccionada,
            "Entrada": EntradaSeleccionada,
            "Plato Principal": PlatoPrincipalSeleccionado,
            "Postre": PostreSeleccionado,
            "Mesa Dulce": MesaDulceSeleccionada,
            "Pata Flambeada": PataFlambeadaSeleccionada,
        }

        motores_objetivo = (
            [m for m in (self._motor_ninos, self._motor_adultos) if m is not None]
            if self._es_diferenciado_activo
            else [self._ultimo_motor]
        )
        motor_ref = motores_objetivo[0]

        self._quitar_componentes.clear()
        cambios_etiqueta: list[tuple[str, str]] = []

        for etiqueta, cmb in self._cmb_componentes.items():
            seleccion = cmb.currentText()
            if not seleccion or seleccion.startswith("("):
                continue
            if seleccion == OPCION_QUITAR:
                self._quitar_componentes.add(etiqueta)
                self._overrides_componentes.pop(etiqueta, None)
            else:
                cls_fact = mapa_clases.get(etiqueta)
                actual_fact = next((f for f in motor_ref.facts.values() if isinstance(f, cls_fact)), None) if cls_fact else None
                actual_desc = (actual_fact.get("descripcion") or "") if actual_fact else ""
                actual_base = actual_desc.replace(" (elegido por el cliente)", "")
                if seleccion not in (actual_desc, actual_base):
                    self._overrides_componentes[etiqueta] = seleccion
                    cambios_etiqueta.append((etiqueta, seleccion))

        bebidas_marcadas = [
            chk.text().strip()
            for chk in self._chk_bebidas_multi
            if chk.isEnabled() and chk.isChecked()
        ]
        bebidas_actuales: list[str] = []
        for f in motor_ref.facts.values():
            if isinstance(f, BebidasSeleccionadas):
                det = (f.get("detalle") or "").strip()
                if ":" in det:
                    det = det.split(":", 1)[1].strip()
                bebidas_actuales = [p.strip() for p in det.split(",") if p.strip()]
        if bebidas_marcadas and set(bebidas_marcadas) != set(bebidas_actuales):
            self._bebidas_seleccionadas = bebidas_marcadas
            cambios_etiqueta.append(("bebida", ", ".join(bebidas_marcadas)))

        etapa_reinferencia = ""
        if cambios_etiqueta:
            self._nro_reinferencia += 1
            etapa_reinferencia = (
                f"Re-inferencia #{self._nro_reinferencia} · cambios del cliente: "
                + ", ".join(f"{e} → {o}" for e, o in cambios_etiqueta)
            )
        for motor in motores_objetivo:
            if etapa_reinferencia:
                motor.iniciar_etapa(etapa_reinferencia)
            for etiq, opc in cambios_etiqueta:
                self._ejecutar_cambio_etiqueta_en_motor(motor, etiq, opc)
            if self._quitar_componentes:
                self._aplicar_protecciones_a_motor(motor, max(1, self.spn_invitados.value()))

        if self._es_diferenciado_activo and self._motor_ninos and self._motor_adultos:
            self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
        else:
            self._mostrar_resultados(self._ultimo_motor, list(self._ultimo_motor.facts.values()))
        self._actualizar_desplegables_modificacion(list(self._ultimo_motor.facts.values()))

        self.tabs.setCurrentIndex(0)  # volver al "Resumen de Propuesta" para ver la propuesta actualizada
        no_aplicados = sorted({
            etiq for m in motores_objetivo for etiq in self._cambios_no_aplicados(m, cambios_etiqueta)
        })
        if no_aplicados:
            QMessageBox.warning(
                self,
                "Cambios sin aplicar",
                "El motor no pudo aplicar el cambio en: " + ", ".join(no_aplicados)
                + ".\nRevisá la pestaña 'Reglas Disparadas'.",
            )
        else:
            QMessageBox.information(
                self,
                "Modificación aplicada",
                "Se aplicaron los cambios mediante las reglas del motor (R33e/R33f).",
            )

    def _cambios_no_aplicados(self, motor: MotorMenu, cambios: list[tuple[str, str]]) -> list[str]:
        """Devuelve las etiquetas cuyo cambio NO quedó reflejado en los hechos del motor."""
        clases = {
            "Recepción": RecepcionSeleccionada,
            "Entrada": EntradaSeleccionada,
            "Plato Principal": PlatoPrincipalSeleccionado,
            "Postre": PostreSeleccionado,
            "Mesa Dulce": MesaDulceSeleccionada,
            "Pata Flambeada": PataFlambeadaSeleccionada,
        }
        faltan: list[str] = []
        for etiqueta, opcion in cambios:
            if etiqueta == "bebida":
                ok = any(
                    isinstance(f, BebidasSeleccionadas)
                    and "elegidas por el cliente" in (f.get("detalle") or "").lower()
                    for f in motor.facts.values()
                )
            else:
                cls_fact = clases.get(etiqueta)
                ok = bool(cls_fact) and any(
                    isinstance(f, cls_fact) and (f.get("descripcion") or "").startswith(opcion)
                    for f in motor.facts.values()
                )
            if not ok:
                faltan.append(etiqueta)
        return faltan

    def _aplicar_aceptacion_en_motores(self, acepta: bool):
        motores_objetivo = (
            [m for m in (self._motor_ninos, self._motor_adultos) if m is not None]
            if self._es_diferenciado_activo
            else ([self._ultimo_motor] if self._ultimo_motor else [])
        )
        for motor in motores_objetivo:
            for f in list(motor.facts.values()):
                if isinstance(f, RespuestaCliente):
                    motor.retract(f)
                elif isinstance(f, EstadoPago):
                    motor.retract(f)
                elif isinstance(f, EstadoProceso) and f.get("propuesta_rechazada") is True:
                    motor.retract(f)
            motor.iniciar_etapa(
                "Decisión del cliente: propuesta aceptada" if acepta else "Decisión del cliente: propuesta rechazada"
            )
            motor.declare(RespuestaCliente(acepta=acepta))
            motor.run()

        if self._es_diferenciado_activo and self._motor_ninos and self._motor_adultos:
            self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
        elif self._ultimo_motor:
            self._mostrar_resultados(self._ultimo_motor, list(self._ultimo_motor.facts.values()))

    def aplicar_contratacion_paso4(self):
        if not self._ultimo_motor:
            QMessageBox.information(self, "Sin propuesta", "Primero ejecutá la inferencia en el Paso 2.")
            return

        acepta = self.rb_aceptar_p3.isChecked()
        congelar = self.chk_congelar.isChecked()
        estado_pago = self.cmb_estado_pago.currentData() or self.cmb_estado_pago.currentText()
        dias_antes = self._dias_hasta_evento()

        motores_objetivo = (
            [m for m in (self._motor_ninos, self._motor_adultos) if m is not None]
            if self._es_diferenciado_activo
            else [self._ultimo_motor]
        )

        for motor in motores_objetivo:
            for f in list(motor.facts.values()):
                if isinstance(f, RespuestaCliente):
                    motor.retract(f)
                elif isinstance(f, EstadoPago):
                    motor.retract(f)
                elif isinstance(f, CongelamientoPrecio):
                    motor.retract(f)
                elif isinstance(f, EstadoProceso) and f.get("propuesta_rechazada") is True:
                    motor.retract(f)
            motor.iniciar_etapa("Contratación (Paso 4)")
            motor.declare(RespuestaCliente(acepta=acepta))
            if congelar:
                motor.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=max(1, dias_antes // 30)))
            motor.declare(EstadoPago(estado=estado_pago))
            motor.run()

        if self._es_diferenciado_activo and self._motor_ninos and self._motor_adultos:
            self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
        else:
            hechos = list(self._ultimo_motor.facts.values())
            self._mostrar_resultados(self._ultimo_motor, hechos)

        estado_txt = "Propuesta ACEPTADA" if acepta else "Propuesta RECHAZADA"
        fecha_reservada = any(
            f.get("fecha_reservada") is True
            for m in motores_objetivo
            for f in m.facts.values()
            if isinstance(f, EstadoProceso)
        )
        reserva_txt = "Fecha RESERVADA" if fecha_reservada else "Fecha NO reservada"
        texto_mostrar_pago = self.cmb_estado_pago.currentText()
        QMessageBox.information(self, "Contratación", f"{estado_txt}\n{reserva_txt}\nPago: {texto_mostrar_pago}")

    # ── Renderizado de resultados ────────────────────────────

    def _formatear_menu_de_motor(self, motor: MotorMenu, titulo_bloque: str) -> tuple[list[str], float, float]:
        hechos = list(motor.facts.values())

        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        lineas: list[str] = [f"=== {titulo_bloque} ==="]
        evs = obtener(Evento)
        if evs:
            ev = evs[0]
            lineas.append(f"- Invitados: {ev.get('invitados')} | Mes: {ev.get('mes')}")

        for etiqueta, clase in [
            ("Recepción", RecepcionSeleccionada),
            ("Entrada", EntradaSeleccionada),
            ("Plato Principal", PlatoPrincipalSeleccionado),
            ("Postre", PostreSeleccionado),
            ("Mesa Dulce", MesaDulceSeleccionada),
            ("Pata Flambeada", PataFlambeadaSeleccionada),
        ]:
            items = obtener(clase)
            if items:
                lineas.append(f"  * {etiqueta}: {items[0].get('descripcion')} (${items[0].get('costo'):,.0f})")
            else:
                lineas.append(f"  * {etiqueta}: [Retirado o no incluido] ($0)")

        beb_sel = obtener(BebidasSeleccionadas)
        if beb_sel:
            lineas.append(f"  * Bebida: {beb_sel[-1].get('detalle')}")

        c_comida = obtener(CostoTotalComida)
        c_beb = obtener(CostoBebidas)
        sub_c = float(c_comida[0].get("importe") or 0) if c_comida else 0.0
        sub_b = float(c_beb[0].get("importe") or 0) if c_beb else 0.0
        lineas.append(f"  Subtotal comida: ${sub_c:,.0f} | Subtotal bebidas: ${sub_b:,.0f}")
        lineas.append("")
        return lineas, sub_c, sub_b

    def _mostrar_resultados_diferenciados(self, motor_ninos: MotorMenu, motor_adultos: MotorMenu):
        lineas: list[str] = ["PROPUESTA CON MENÚ DIFERENCIADO", ""]
        l_ninos, c_n, b_n = self._formatear_menu_de_motor(motor_ninos, "MENÚ LUNCH (NIÑOS)")
        l_adultos, c_a, b_a = self._formatear_menu_de_motor(motor_adultos, "MENÚ CENA / ALMUERZO (ADULTOS)")

        lineas.extend(l_ninos)
        lineas.extend(l_adultos)

        total_comida = c_n + c_a
        total_bebidas = b_n + b_a
        total_general = total_comida + total_bebidas

        lineas.append("PRESUPUESTO TOTAL ESTIMADO (DIFERENCIADO)")
        lineas.append(f"- Presupuesto disponible del cliente: ${self.spn_presupuesto.value():,.0f}")
        lineas.append(f"- Total comida (niños + adultos): ${total_comida:,.0f}")
        lineas.append(f"- Total bebidas: ${total_bebidas:,.0f}")
        lineas.append(f"- TOTAL GENERAL: ${total_general:,.0f}")
        lineas.append("")

        ajustes_n = [h.get("modificaciones") for h in motor_ninos.facts.values() if isinstance(h, AjustePresupuestario)]
        ajustes_a = [h.get("modificaciones") for h in motor_adultos.facts.values() if isinstance(h, AjustePresupuestario)]
        if ajustes_n or ajustes_a:
            lineas.append("AJUSTES Y CAMBIOS APLICADOS")
            for aj in ajustes_n:
                lineas.append(f"  ⚠ [Niños] {aj}")
            for aj in ajustes_a:
                lineas.append(f"  ⚠ [Adultos] {aj}")
            lineas.append("")

        recargos_n = [e.get("recargo") for e in motor_ninos.facts.values() if isinstance(e, EstadoProceso) and e.get("recargo")]
        recargos_a = [e.get("recargo") for e in motor_adultos.facts.values() if isinstance(e, EstadoProceso) and e.get("recargo")]
        if recargos_n or recargos_a:
            lineas.append("RECARGO POR MODIFICACIÓN")
            for rec_txt in recargos_n:
                lineas.append(f"  ⚠ [Niños] {rec_txt}")
            for rec_txt in recargos_a:
                lineas.append(f"  ⚠ [Adultos] {rec_txt}")
            lineas.append("")

        texto_final = "\n".join(lineas)
        self.txt_resumen.setPlainText(texto_final)
        self._mostrar_trazabilidad(motor_adultos, motor_secundario=motor_ninos, titulo_secundario="Menú Niños (Lunch)", titulo_principal="Menú Adultos (Cena/Almuerzo)")

    def _mostrar_resultados(self, motor: MotorMenu, hechos: list):
        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        lineas: list[str] = []
        estados = obtener(EstadoProceso)

        if any(e.get("continuar_presupuesto") is False for e in estados):
            lineas += [
                "FECHA NO DISPONIBLE",
                "Ya existen 2 eventos confirmados para la fecha solicitada.",
            ]
            texto_bloq = "\n".join(lineas)
            self.txt_resumen.setPlainText(texto_bloq)
            self._mostrar_trazabilidad(motor)
            return

        evs = obtener(Evento)
        if evs:
            ev = evs[0]
            cat = obtener(InferenciaEvento)
            tmp = obtener(TemporadaClimatica)
            lineas.append("DATOS DEL EVENTO")
            lineas.append(f"- Tipo: {ev.get('tipo')} | Fecha: {ev.get('fecha')} ({ev.get('mes')})")
            lineas.append(f"- Invitados: {ev.get('invitados')}")
            if cat:
                lineas.append(f"- Categoría predominante: {cat[0].get('categoria_predominante')}")
            if tmp:
                lineas.append(f"- Temporada: {tmp[0].get('temporada')}")
            lineas.append("")

        mod_m = obtener(ModalidadMenu)
        prop_cat = obtener(PropuestaCateringSeleccionada)
        if mod_m:
            lineas.append("MODALIDAD DE MENÚ")
            lineas.append(f"- Modalidad: {mod_m[0].get('modalidad')}")
            if prop_cat:
                lineas.append(f"  → Propuesta: {prop_cat[0].get('propuesta')} ({prop_cat[0].get('motivo')})")
            lineas.append("")

        servicios = obtener(ServicioIncluido)
        if servicios:
            lineas.append("SERVICIOS INCLUIDOS")
            lineas.append("- " + ", ".join(s.get("nombre") for s in servicios))
            lineas.append("")

        lineas.append("COMPONENTES DEL MENÚ")
        for etiqueta, clase in [
            ("Recepción", RecepcionSeleccionada),
            ("Entrada", EntradaSeleccionada),
            ("Plato Principal", PlatoPrincipalSeleccionado),
            ("Postre", PostreSeleccionado),
            ("Mesa Dulce", MesaDulceSeleccionada),
            ("Pata Flambeada", PataFlambeadaSeleccionada),
        ]:
            items = obtener(clase)
            if items:
                lineas.append(f"- {etiqueta}: {items[0].get('descripcion')} (${items[0].get('costo'):,.0f})")
            else:
                lineas.append(f"- {etiqueta}: [Retirado o no incluido] ($0)")
        lineas.append("")

        alts = (
            obtener(AlternativaVegana)
            + obtener(AlternativaVegetariana)
            + obtener(AlternativaSinTACC)
            + obtener(AlternativaSinLactosa)
        )
        if alts:
            lineas.append("ALTERNATIVAS ALIMENTARIAS")
            for a in alts:
                lineas.append(f"- {a.get('detalle')}")
            lineas.append("")

        criterios = obtener(CriteriosAdaptacion)
        if criterios:
            lineas.append("CRITERIOS DE ADAPTACIÓN")
            for c in criterios:
                lineas.append(f"- {c.get('criterio')}")
            lineas.append("")

        mod_beb = obtener(ModalidadServicioBebidas)
        c_beb = obtener(CostoBebidas)
        beb_sel = obtener(BebidasSeleccionadas)
        if mod_beb or c_beb or beb_sel:
            lineas.append("BEBIDAS")
            if mod_beb:
                lineas.append(f"- Modalidad: {mod_beb[-1].get('modalidad')} ({mod_beb[-1].get('detalle')})")
            if beb_sel:
                lineas.append(f"- Selección: {beb_sel[-1].get('detalle')}")
            if c_beb:
                lineas.append(f"- Costo bebidas: ${c_beb[0].get('importe'):,.0f}")
            lineas.append("")

        lineas.append("PRESUPUESTO Y AJUSTES")
        disponible = self.spn_presupuesto.value()
        lineas.append(f"- Presupuesto disponible del cliente: ${disponible:,.0f}")
        c_comida = obtener(CostoTotalComida)
        if c_comida:
            lineas.append(f"- Subtotal comida: ${c_comida[0].get('importe'):,.0f}")
        if c_beb:
            lineas.append(f"- Subtotal bebidas: ${c_beb[0].get('importe'):,.0f}")
        p_est = obtener(PresupuestoTotalEstimado)
        if p_est:
            lineas.append(f"- TOTAL ESTIMADO: ${p_est[0].get('importe'):,.0f}")
        lineas.append("")

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            lineas.append("AJUSTES Y CAMBIOS APLICADOS")
            for aj in ajustes:
                lineas.append(f"  ⚠ {aj.get('modificaciones')}")
            lineas.append("")

        recargos = [e.get("recargo") for e in estados if e.get("recargo")]
        if recargos:
            lineas.append("RECARGO POR MODIFICACIÓN")
            for rec_txt in recargos:
                lineas.append(f"  ⚠ {rec_txt}")
            lineas.append("")

        val_pres = obtener(EstadoValidacionPresupuestaria)
        if val_pres and val_pres[0].get("valido") is False:
            lineas.append("ESTADO DE PRESUPUESTO: INSUFICIENTE")
            lineas.append("  El presupuesto disponible no alcanza para cubrir los costos mínimos.")
            lineas.append("  Se sugiere aumentar el presupuesto o modificar el plato principal.")
            lineas.append("")
        elif val_pres and val_pres[0].get("valido") is True:
            lineas.append("ESTADO DE PRESUPUESTO: VÁLIDO")
            lineas.append("  La propuesta se ajusta al presupuesto disponible.")
            lineas.append("")

        texto_final = "\n".join(lineas)
        self.txt_resumen.setPlainText(texto_final)
        self._mostrar_trazabilidad(motor)

    def _mostrar_trazabilidad(
        self,
        motor: MotorMenu,
        motor_secundario: MotorMenu | None = None,
        titulo_principal: str = "",
        titulo_secundario: str = "",
    ):
        """Muestra en la pestaña Reglas Disparadas las activaciones y hechos en formato Condición → Acción."""
        html_doc = self._generar_html_reglas_disparadas(
            motor,
            motor_secundario=motor_secundario,
            titulo_principal=titulo_principal,
            titulo_secundario=titulo_secundario,
        )
        self.txt_reglas_disparadas.setHtml(html_doc)
        # Si hubo re-inferencias, llevar la vista a la última etapa (las anteriores quedan más arriba)
        if len({x.get("etapa") for x in getattr(motor, "_traza_activaciones", [])}) > 1:
            self.txt_reglas_disparadas.scrollToAnchor("ultima_etapa")

    def _generar_html_reglas_disparadas(
        self,
        motor: MotorMenu,
        motor_secundario: MotorMenu | None = None,
        titulo_principal: str = "",
        titulo_secundario: str = "",
    ) -> str:
        html_partes: list[str] = [
            "<div style='font-family: Segoe UI, sans-serif; background-color: #ffffff; color: #0f172a;'>"
        ]

        def render_bloque(m: MotorMenu, subtitulo: str = ""):
            bloque_html = []
            if subtitulo:
                bloque_html.append(
                    f"<h2 style='color: #0369a1; font-size: 16px; border-bottom: 2px solid #bae6fd; "
                    f"padding-bottom: 4px; margin-top: 14px;'>{subtitulo}</h2>"
                )

            activaciones = getattr(m, "_traza_activaciones", [])
            if not activaciones:
                bloque_html.append(
                    "<p style='color: #64748b; font-style: italic;'>No se registraron activaciones en este motor.</p>"
                )
                return "".join(bloque_html)

            etapas_seq: list[str] = []
            for a_ in activaciones:
                e_ = a_.get("etapa") or "Inferencia inicial"
                if not etapas_seq or etapas_seq[-1] != e_:
                    etapas_seq.append(e_)

            bloque_html.append(
                f"<p style='color: #475569; font-size: 13px; margin-bottom: 12px;'>"
                f"Total de reglas ejecutadas: <b>{len(activaciones)}</b> en <b>{len(etapas_seq)}</b> etapa(s). "
                f"Las reglas de cada re-inferencia se agregan a continuación de las anteriores.</p>"
            )

            n_etapa = 0
            etapa_previa = None
            for act in activaciones:
                etapa = act.get("etapa") or "Inferencia inicial"
                if etapa != etapa_previa:
                    etapa_previa = etapa
                    n_etapa += 1
                    ancla = "<a name='ultima_etapa'></a>" if (m is motor and n_etapa == len(etapas_seq)) else ""
                    bloque_html.append(
                        f"{ancla}<h3 style='color: #0f766e; font-size: 14px; background: #ecfeff; "
                        f"border: 1px solid #99f6e4; border-radius: 6px; padding: 6px 10px; "
                        f"margin: 16px 0 10px 0;'>Etapa {n_etapa} — {_escapar_html(etapa)}</h3>"
                    )
                num = act.get("orden", 1)
                regla = act.get("regla", "Regla")
                modulo = act.get("modulo", "General")
                condiciones = act.get("hechos_condicion", [])
                acciones = act.get("acciones", [])

                bloque_html.append(
                    "<div style='background-color: #ffffff; border: 1px solid #e2e8f0; border-left: 4px solid #0284c7; "
                    "border-radius: 6px; padding: 10px 14px; margin-bottom: 12px; box-shadow: 0 1px 3px rgba(0,0,0,0.03);'>"
                )
                # Título de la regla en azul/celeste legible con buen contraste
                bloque_html.append(
                    f"<div style='font-size: 14px; font-weight: bold; color: #0284c7; margin-bottom: 6px;'>"
                    f"#{num} &nbsp; {regla} &nbsp; "
                    f"<span style='font-size: 11px; font-weight: normal; color: #475569; background: #f1f5f9; "
                    f"padding: 2px 7px; border-radius: 4px; border: 1px solid #cbd5e1;'>{modulo}</span></div>"
                )

                # Condición
                bloque_html.append(
                    "<div style='margin-top: 6px; margin-bottom: 4px;'>"
                    "<span style='color: #b45309; font-weight: bold; font-size: 12px;'>🔍 Condición cumplida:</span>"
                    "<ul style='margin: 4px 0 6px 18px; padding: 0; color: #1e293b; font-size: 12px;'>"
                )
                if condiciones:
                    for cond in condiciones:
                        cls_nombre = cond.get("clase", "Hecho")
                        vals = cond.get("valores", {})
                        vals_str = ", ".join(f"<b>{k}</b>: {v}" for k, v in vals.items() if not str(k).startswith("__"))
                        bloque_html.append(f"<li style='margin-bottom: 2px;'><b>{cls_nombre}</b>({vals_str})</li>")
                else:
                    bloque_html.append("<li style='color: #64748b;'>Condiciones iniciales satisfechas</li>")
                bloque_html.append("</ul></div>")

                # Acción
                bloque_html.append(
                    "<div style='margin-top: 4px;'>"
                    "<span style='color: #15803d; font-weight: bold; font-size: 12px;'>⚡ Acción / Hecho:</span>"
                    "<ul style='margin: 4px 0 2px 18px; padding: 0; color: #1e293b; font-size: 12px;'>"
                )
                if acciones:
                    for acc in acciones:
                        tipo_acc = acc.get("tipo", "DECLARE")
                        cls_acc = acc.get("clase", "Hecho")
                        vals_acc = acc.get("valores", {})
                        vals_acc_str = ", ".join(f"<b>{k}</b>: {v}" for k, v in vals_acc.items() if not str(k).startswith("__"))
                        badge_color = "#16a34a" if tipo_acc == "DECLARE" else ("#d97706" if tipo_acc == "MODIFY" else "#dc2626")
                        bloque_html.append(
                            f"<li style='margin-bottom: 2px;'>"
                            f"<span style='font-size: 10px; font-weight: bold; color: {badge_color}; background: #f8fafc; "
                            f"padding: 1px 5px; border-radius: 3px; border: 1px solid #cbd5e1;'>{tipo_acc}</span> "
                            f"<b>{cls_acc}</b>({vals_acc_str})</li>"
                        )
                else:
                    bloque_html.append("<li style='color: #64748b;'>Sin hechos modificados directamente en la base</li>")
                bloque_html.append("</ul></div>")

                bloque_html.append("</div>")

            return "".join(bloque_html)

        if motor_secundario:
            html_partes.append(
                f"<h1 style='color: #1d4ed8; font-size: 18px; margin-top: 4px; margin-bottom: 10px;'>"
                f"Traza de Activaciones (Menú Diferenciado)</h1>"
            )
            html_partes.append(render_bloque(motor, subtitulo=titulo_principal or "Menú Principal (Adultos)"))
            html_partes.append(render_bloque(motor_secundario, subtitulo=titulo_secundario or "Menú Secundario (Niños)"))
        else:
            html_partes.append(
                f"<h1 style='color: #1d4ed8; font-size: 18px; margin-top: 4px; margin-bottom: 10px;'>"
                f"Traza de Activaciones de Reglas (Condición → Acción)</h1>"
            )
            html_partes.append(render_bloque(motor))

        html_partes.append("</div>")
        return "".join(html_partes)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    _aplicar_tema_blanco_estatico(app)
    ventana = VentanaSistemaExperto()
    ventana.show()
    sys.exit(app.exec())