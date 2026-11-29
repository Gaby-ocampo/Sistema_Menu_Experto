import sys
from datetime import date, datetime
from PySide6.QtCore import QPointF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPalette, QPen
from PySide6.QtWidgets import (
    QApplication,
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
    QScrollArea,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QTabWidget,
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
            ("Iniciales", "inicial"),
            ("Intermedios", "intermedio"),
            ("Finales", "final"),
            ("Alerta / Bloqueo", "alerta"),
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

    def actualizar_arbol(self, hechos):
        self.scene.clear()

        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        def resumir(texto, max_len=34):
            texto = str(texto).replace("\n", " ")
            return texto if len(texto) <= max_len else texto[: max_len - 3] + "..."

        col0, col1, col2, col3 = [], [], [], []

        disp = obtener(DisponibilidadFecha)
        if disp:
            col0.append((
                "disponibilidad", "DisponibilidadFecha",
                f"confirmados: {disp[0].get('eventos_confirmados')}", "inicial", str(dict(disp[0]))
            ))

        evs = obtener(Evento)
        if evs:
            e = evs[0]
            col0.append((
                "evento", "Evento",
                f"{e.get('tipo')} | {e.get('invitados')} inv. ({e.get('mes')})", "inicial", str(dict(e))
            ))

        srvs = obtener(SolicitudServicios)
        if srvs:
            s = srvs[0]
            activos = [
                k.replace("servicio_", "")
                for k in ("servicio_comida", "servicio_bebidas", "servicio_completo")
                if s.get(k)
            ]
            col0.append((
                "solicitud", "SolicitudServicios",
                ", ".join(activos) or "ninguno", "inicial", str(dict(s))
            ))

        mod_m = obtener(ModalidadMenu)
        if mod_m:
            col0.append((
                "modalidad_menu", "ModalidadMenu",
                f"modalidad: {mod_m[0].get('modalidad')}", "inicial", str(dict(mod_m[0]))
            ))

        restr = obtener(RestriccionAlimentaria)
        if restr:
            tipos = ", ".join(r.get("tipo", "") for r in restr)
            col0.append((
                "restricciones", "RestriccionAlimentaria",
                resumir(tipos), "inicial", "\n".join(str(dict(r)) for r in restr)
            ))

        prefs = obtener(PreferenciasGastronomicas)
        if prefs:
            p = prefs[0]
            menu_esp = p.get("menu_especial") or "sin especificar"
            col0.append((
                "menu_especial", "PreferenciasGastronomicas",
                resumir(menu_esp), "inicial", str(dict(p))
            ))

        ped_b = obtener(PedidoBebidas)
        if ped_b:
            col0.append((
                "pedido_bebidas", "PedidoBebidas",
                f"modalidad: {ped_b[0].get('modalidad')}", "inicial", str(dict(ped_b[0]))
            ))

        pres_c = obtener(PresupuestoCliente)
        if pres_c:
            col0.append((
                "presupuesto_cliente", "PresupuestoCliente",
                f"${pres_c[0].get('disponible'):,.0f}", "inicial", str(dict(pres_c[0]))
            ))

        resp_c = obtener(RespuestaCliente)
        if resp_c:
            col0.append((
                "respuesta_cliente", "RespuestaCliente",
                f"acepta: {'Sí' if resp_c[0].get('acepta') else 'No'}", "inicial", str(dict(resp_c[0]))
            ))

        cong = obtener(CongelamientoPrecio)
        if cong:
            c = cong[0]
            col0.append((
                "congelamiento", "CongelamientoPrecio",
                f"acordado: {'Sí' if c.get('acordado') else 'No'} ({c.get('meses_anticipacion')}m)",
                "inicial", str(dict(c))
            ))

        pago = obtener(EstadoPago)
        if pago:
            col0.append((
                "estado_pago", "EstadoPago",
                f"{pago[0].get('estado')}", "inicial", str(dict(pago[0]))
            ))

        mod_c = obtener(ModificacionContratacion)
        if mod_c:
            mc = mod_c[0]
            col0.append((
                "modificacion", "ModificacionContratacion",
                f"{mc.get('tipo_modificacion')} ({mc.get('dias_antes_evento')}d)",
                "inicial", str(dict(mc))
            ))

        estados = obtener(EstadoProceso)
        bloqueado_fecha = any(e.get("continuar_presupuesto") is False for e in estados)
        if estados:
            etiqueta_est = "FECHA NO DISPONIBLE" if bloqueado_fecha else "armado_menu=True"
            color_est = "alerta" if bloqueado_fecha else "intermedio"
            col1.append((
                "estado_proceso", "EstadoProceso", etiqueta_est, color_est,
                "\n".join(str(dict(e)) for e in estados)
            ))

        srv_inc = obtener(ServicioIncluido)
        if srv_inc:
            col1.append((
                "servicios", f"ServicioIncluido ({len(srv_inc)})",
                resumir(", ".join(s.get("nombre", "") for s in srv_inc)), "intermedio",
                "\n".join(str(dict(s)) for s in srv_inc)
            ))

        tipo_ev = obtener(TipoEventoIdentificado)
        if tipo_ev:
            col1.append((
                "tipo_evento", "TipoEventoIdentificado",
                f"{tipo_ev[0].get('tipo')}", "intermedio", str(dict(tipo_ev[0]))
            ))

        inf_ev = obtener(InferenciaEvento)
        if inf_ev:
            col1.append((
                "inferencia_evento", "InferenciaEvento",
                f"cat: {inf_ev[0].get('categoria_predominante')}", "intermedio", str(dict(inf_ev[0]))
            ))

        temp = obtener(TemporadaClimatica)
        if temp:
            col1.append((
                "temporada", "TemporadaClimatica",
                f"temporada: {temp[0].get('temporada')}", "intermedio", str(dict(temp[0]))
            ))

        alts = (
            obtener(AlternativaVegana)
            + obtener(AlternativaVegetariana)
            + obtener(AlternativaSinTACC)
            + obtener(AlternativaSinLactosa)
        )
        if alts:
            nombres_alt = ", ".join(type(a).__name__.replace("Alternativa", "") for a in alts)
            col1.append((
                "alternativas", f"Alternativas ({len(alts)})", resumir(nombres_alt), "intermedio",
                "\n".join(f"{type(a).__name__}: {dict(a)}" for a in alts)
            ))

        crits = obtener(CriteriosAdaptacion)
        if crits:
            col1.append((
                "criterios", f"CriteriosAdaptacion ({len(crits)})",
                resumir(crits[0].get("criterio", "")), "intermedio",
                "\n".join(str(dict(c)) for c in crits)
            ))

        mod_beb = obtener(ModalidadServicioBebidas)
        if mod_beb:
            col1.append((
                "mod_bebidas", "ModalidadServicioBebidas",
                f"{mod_beb[-1].get('modalidad')}", "intermedio",
                "\n".join(str(dict(m)) for m in mod_beb)
            ))

        beb_sel = obtener(BebidasSeleccionadas)
        if beb_sel:
            col1.append((
                "bebidas_sel", f"BebidasSeleccionadas ({len(beb_sel)})",
                resumir(beb_sel[-1].get("detalle", "")), "intermedio",
                "\n".join(str(dict(b)) for b in beb_sel)
            ))

        comp_clases = [
            ("Recepción", RecepcionSeleccionada),
            ("Entrada", EntradaSeleccionada),
            ("Principal", PlatoPrincipalSeleccionado),
            ("Postre", PostreSeleccionado),
            ("Mesa Dulce", MesaDulceSeleccionada),
            ("Pata", PataFlambeadaSeleccionada),
        ]
        comps_presentes = [(nombre, obtener(cls)[0]) for nombre, cls in comp_clases if obtener(cls)]
        if comps_presentes:
            desc = ", ".join(n for n, _ in comps_presentes)
            tip = "\n".join(f"{n}: {dict(f)}" for n, f in comps_presentes)
            col2.append((
                "componentes_menu", f"Componentes Menú ({len(comps_presentes)}/6)",
                resumir(desc), "intermedio", tip
            ))

        c_comida = obtener(CostoTotalComida)
        if c_comida:
            col2.append((
                "costo_comida", "CostoTotalComida",
                f"${c_comida[0].get('importe'):,.0f}", "intermedio", str(dict(c_comida[0]))
            ))

        c_beb = obtener(CostoBebidas)
        if c_beb:
            col2.append((
                "costo_bebidas", "CostoBebidas",
                f"${c_beb[0].get('importe'):,.0f}", "intermedio", str(dict(c_beb[0]))
            ))

        p_est = obtener(PresupuestoTotalEstimado)
        if p_est:
            col2.append((
                "presupuesto_total", "PresupuestoTotalEstimado",
                f"${p_est[0].get('importe'):,.0f}", "intermedio", str(dict(p_est[0]))
            ))

        val_alim = obtener(EstadoValidacionAlimentaria)
        if val_alim:
            col2.append((
                "val_alimentaria", "ValidaciónAlimentaria",
                f"válido: {'Sí' if val_alim[0].get('valido') else 'No'}", "intermedio",
                str(dict(val_alim[0]))
            ))

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            col2.append((
                "ajustes", f"AjustePresupuestario ({len(ajustes)})",
                resumir(ajustes[-1].get("modificaciones", "")), "alerta",
                "\n".join(str(dict(a)) for a in ajustes)
            ))

        val_pres = obtener(EstadoValidacionPresupuestaria)
        if val_pres:
            ok_pres = val_pres[0].get("valido") is True
            col2.append((
                "val_presupuestaria", "ValidaciónPresupuestaria",
                f"válido: {'Sí' if ok_pres else 'No'}",
                "intermedio" if ok_pres else "alerta", str(dict(val_pres[0]))
            ))

        props = obtener(PropuestaFinal)
        if props:
            p = props[0]
            col3.append((
                "propuesta_final", "PropuestaFinal",
                f"${p.get('presupuesto_total'):,.0f} | Aceptada: {'Sí' if p.get('aceptada') else 'No'}",
                "final", str(dict(p))
            ))

        acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
        recargos = [e.get("recargo") for e in estados if "recargo" in e]
        reservas = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]
        if bloqueado_fecha:
            col3.append((
                "resultado_final", "Resultado Final", "Bloqueado: fecha sin cupo", "alerta",
                "R3: 2 eventos confirmados"
            ))
        elif val_pres and val_pres[0].get("valido") is False:
            col3.append((
                "resultado_final", "Resultado Final", "Presupuesto insuficiente", "alerta",
                "R32c: revisar plato o presupuesto"
            ))
        elif acciones or recargos or reservas:
            res_txt = "Fecha reservada" if (reservas and reservas[-1]) else "Pendiente de seña"
            if recargos:
                res_txt += " (+recargo)"
            tip_res = "\n".join(acciones + recargos)
            col3.append((
                "resultado_final", "Contratación", res_txt,
                "final" if (reservas and reservas[-1]) else "intermedio", tip_res
            ))

        columnas = [
            ("1. Hechos Iniciales", col0),
            ("2. Análisis y Adaptación", col1),
            ("3. Selección, Costos y Validación", col2),
            ("4. Hechos Finales", col3),
        ]
        node_w, node_h = 270, 70
        col_gap, row_gap = 95, 22
        top_margin, left_margin = 55, 20
        max_rows = max((len(c[1]) for c in columnas), default=1)
        total_h = max_rows * (node_h + row_gap)
        posiciones = {}
        font_header = QFont("Segoe UI", 12, QFont.Weight.Bold)
        font_title = QFont("Segoe UI", 11, QFont.Weight.Bold)
        font_sub = QFont("Segoe UI", 10)

        for col_idx, (titulo_col, items) in enumerate(columnas):
            x = left_margin + col_idx * (node_w + col_gap)
            hdr = self.scene.addSimpleText(titulo_col, font_header)
            hdr.setBrush(QBrush(QColor("#334155")))
            hdr.setPos(x, 14)
            if not items:
                continue
            col_h = len(items) * node_h + (len(items) - 1) * row_gap
            y_start = top_margin + max(0, (total_h - col_h) / 2)
            for row_idx, (nid, titulo, detalle, tipo, tooltip) in enumerate(items):
                y = y_start + row_idx * (node_h + row_gap)
                bg, border, fg = self.PALETA[tipo]
                rect = QGraphicsRectItem(x, y, node_w, node_h)
                rect.setBrush(QBrush(QColor(bg)))
                rect.setPen(QPen(QColor(border), 1.6))
                rect.setToolTip(tooltip)
                rect.setZValue(2)
                self.scene.addItem(rect)
                t_item = QGraphicsSimpleTextItem(titulo, rect)
                t_item.setFont(font_title)
                t_item.setBrush(QBrush(QColor(fg)))
                t_item.setPos(x + 12, y + 10)
                d_item = QGraphicsSimpleTextItem(detalle, rect)
                d_item.setFont(font_sub)
                d_item.setBrush(QBrush(QColor("#1e293b")))
                d_item.setPos(x + 12, y + 36)
                posiciones[nid] = (x, y, border)

        aristas = [
            ("disponibilidad", "estado_proceso"),
            ("solicitud", "servicios"), ("solicitud", "estado_proceso"), ("solicitud", "costo_bebidas"),
            ("evento", "tipo_evento"), ("evento", "temporada"), ("evento", "costo_comida"), ("evento", "costo_bebidas"),
            ("estado_proceso", "tipo_evento"), ("estado_proceso", "temporada"),
            ("estado_proceso", "componentes_menu"), ("estado_proceso", "resultado_final"),
            ("tipo_evento", "inferencia_evento"), ("tipo_evento", "bebidas_sel"),
            ("inferencia_evento", "criterios"), ("inferencia_evento", "componentes_menu"),
            ("temporada", "criterios"), ("modalidad_menu", "criterios"),
            ("menu_especial", "criterios"), ("menu_especial", "componentes_menu"),
            ("restricciones", "alternativas"),
            ("pedido_bebidas", "mod_bebidas"), ("pedido_bebidas", "bebidas_sel"), ("pedido_bebidas", "costo_bebidas"),
            ("componentes_menu", "costo_comida"), ("componentes_menu", "val_alimentaria"),
            ("componentes_menu", "presupuesto_total"),
            ("bebidas_sel", "presupuesto_total"), ("costo_comida", "presupuesto_total"),
            ("costo_bebidas", "presupuesto_total"),
            ("presupuesto_total", "ajustes"), ("presupuesto_total", "val_presupuestaria"),
            ("presupuesto_total", "propuesta_final"),
            ("presupuesto_cliente", "ajustes"), ("presupuesto_cliente", "val_presupuestaria"),
            ("presupuesto_cliente", "propuesta_final"),
            ("ajustes", "val_presupuestaria"), ("ajustes", "propuesta_final"),
            ("val_alimentaria", "propuesta_final"),
            ("val_presupuestaria", "propuesta_final"), ("val_presupuestaria", "resultado_final"),
            ("propuesta_final", "resultado_final"),
            ("respuesta_cliente", "propuesta_final"), ("respuesta_cliente", "resultado_final"),
            ("estado_pago", "resultado_final"), ("congelamiento", "resultado_final"),
            ("modificacion", "resultado_final"),
        ]
        pen_edge = QPen(QColor("#94a3b8"), 1.3)
        for src, dst in aristas:
            if src not in posiciones or dst not in posiciones:
                continue
            sx, sy, _ = posiciones[src]
            dx, dy, _ = posiciones[dst]
            p1 = QPointF(sx + node_w, sy + node_h / 2)
            p2 = QPointF(dx, dy + node_h / 2)
            mid_x = (p1.x() + p2.x()) / 2
            path = QPainterPath(p1)
            path.cubicTo(QPointF(mid_x, p1.y()), QPointF(mid_x, p2.y()), p2)
            item_path = QGraphicsPathItem(path)
            item_path.setPen(pen_edge)
            item_path.setZValue(1)
            self.scene.addItem(item_path)

        self.ajustar_vista()


# ─────────────────────────────────────────────────────────────
#  Ventana principal
# ─────────────────────────────────────────────────────────────

class VentanaSistemaExperto(QMainWindow):

    TITULOS_PASOS = [
        "Paso 1 de 3 — Evento y Disponibilidad",
        "Paso 2 de 3 — Menú, Restricciones y Bebidas",
        "Paso 3 de 3 — Propuesta, Modificación y Contratación",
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
        self._aplicar_estilos_accesibles()
        self._construir_ui()
        self.cargar_caso_base()

    def _aplicar_estilos_accesibles(self):
        _aplicar_tema_blanco_estatico()
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #ffffff;
                color: #0f172a;
                font-family: "Segoe UI";
                font-size: 14px;
            }
            QScrollArea, QStackedWidget, QSplitter {
                background-color: #ffffff;
            }
            QGroupBox {
                background-color: #ffffff;
                font-size: 15px;
                font-weight: bold;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 14px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
                color: #1e293b;
                background-color: #ffffff;
            }
            QLabel, QCheckBox {
                background-color: transparent;
                color: #0f172a;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #ffffff;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 4px;
                min-height: 30px;
                padding: 3px 8px;
                font-size: 14px;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                color: #0f172a;
                selection-background-color: #2563eb;
                selection-color: #ffffff;
            }
            QCheckBox {
                spacing: 8px;
                padding: 3px 0;
                font-size: 14px;
            }
            QPushButton {
                background-color: #f1f5f9;
                color: #0f172a;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                min-height: 32px;
                padding: 6px 14px;
                font-size: 14px;
            }
            QPushButton:hover {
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
                border-radius: 4px;
            }
            QTabBar::tab {
                background-color: #f1f5f9;
                color: #334155;
                border: 1px solid #cbd5e1;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                font-size: 14px;
                font-weight: bold;
                padding: 8px 16px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #ffffff;
                color: #0f172a;
            }
            QTextEdit {
                background-color: #ffffff;
                color: #0f172a;
                border: none;
                font-family: "Consolas", "Segoe UI";
                font-size: 14px;
                line-height: 1.4;
            }
        """)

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
        self.txt_fecha.setPlaceholderText("Ej: 2027-07-15")
        self.txt_fecha.textChanged.connect(self._actualizar_mes_inferido)

        self.lbl_mes_inferido = QLabel("julio")
        self.lbl_mes_inferido.setStyleSheet(
            "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
            "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
        )

        self.spn_invitados = QSpinBox()
        self.spn_invitados.setRange(1, 5000)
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
        lay_ev.addRow("Fecha (AAAA-MM-DD):", self.txt_fecha)
        lay_ev.addRow("Mes inferido:", self.lbl_mes_inferido)
        lay_ev.addRow("Cantidad de invitados:", self.spn_invitados)
        lay_ev.addRow("Presupuesto disponible ($):", self.spn_presupuesto)
        lay_ev.addRow("Eventos en la fecha:", self.cmb_disp_fecha)
        self.stack_pasos.addWidget(envolver_scroll(grp_evento))

        # ── Paso 2: Menú, Restricciones y Bebidas (juntos) ──
        grp_paso2 = QGroupBox("2. Comida (Menú y Restricciones) y Bebidas")
        lay_p2 = QFormLayout(grp_paso2)
        lay_p2.setVerticalSpacing(10)

        self.chk_srv_comida = QCheckBox("Servicio de comida")
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas = QCheckBox("Servicio de bebidas")
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo = QCheckBox("Servicio completo")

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

        self.chk_vegana = QCheckBox("Vegana")
        self.chk_vegetariana = QCheckBox("Vegetariana")
        self.chk_celiaquia = QCheckBox("Celiaquía (Sin TACC)")
        self.chk_lactosa = QCheckBox("Intolerancia a la lactosa")

        self.cmb_mod_bebidas = QComboBox()
        self.cmb_mod_bebidas.addItems(["libre", "por_cantidad"])

        lay_p2.addRow(self.chk_srv_comida)
        lay_p2.addRow(self.chk_srv_bebidas)
        lay_p2.addRow(self.chk_srv_completo)
        lay_p2.addRow("Modalidad de menú:", self.cmb_modalidad_menu)
        lay_p2.addRow(self.lbl_inv_ninos, self.spn_inv_ninos)
        lay_p2.addRow(self.lbl_inv_adultos, self.spn_inv_adultos)
        lay_p2.addRow("Menú especial:", self.cmb_menu_especial)
        lay_p2.addRow("Restricciones:", self.chk_vegana)
        lay_p2.addRow("", self.chk_vegetariana)
        lay_p2.addRow("", self.chk_celiaquia)
        lay_p2.addRow("", self.chk_lactosa)
        lay_p2.addRow("Modalidad bebidas:", self.cmb_mod_bebidas)
        self.stack_pasos.addWidget(envolver_scroll(grp_paso2))

        # ── Paso 3: Confirmación/Rechazo de propuesta y Contratación ──
        self._widget_paso3 = self._crear_paso3()
        self.stack_pasos.addWidget(envolver_scroll(self._widget_paso3))

        # Barra de navegación
        nav_pasos = QHBoxLayout()
        self.btn_anterior = QPushButton("← Anterior")
        self.btn_anterior.clicked.connect(self.paso_anterior)
        nav_pasos.addWidget(self.btn_anterior)
        nav_pasos.addStretch()

        self.btn_continuar = QPushButton("Continuar →")
        self.btn_continuar.setStyleSheet(
            "font-weight: bold; background: #2563eb; color: white; border-radius: 5px;"
        )
        self.btn_continuar.clicked.connect(self.paso_siguiente)
        nav_pasos.addWidget(self.btn_continuar)

        self.btn_evaluar = QPushButton("Ejecutar Inferencia")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background: #16a34a; color: white; border-radius: 5px;"
        )
        self.btn_evaluar.clicked.connect(self.iniciar_inferencia_animada)
        nav_pasos.addWidget(self.btn_evaluar)

        layout_izq.addLayout(nav_pasos)
        splitter.addWidget(panel_izq)

        # ── Panel derecho (resultados y trazabilidad) ──
        self.tabs = QTabWidget()
        self.txt_resumen = QTextEdit()
        self.txt_resumen.setReadOnly(True)
        self.txt_hechos = QTextEdit()
        self.txt_hechos.setReadOnly(True)
        self.vista_arbol = VistaArbolDecisiones()

        self.tabs.addTab(self.txt_resumen, "Resumen de Propuesta")
        self.tabs.addTab(self.vista_arbol, "Árbol de Decisiones")
        self.tabs.addTab(self.txt_hechos, "Hechos en Memoria (Depuración)")
        splitter.addWidget(self.tabs)
        splitter.setSizes([540, 840])

        self._actualizar_campos_diferenciados(self.cmb_modalidad_menu.currentText())
        self.ir_a_paso(0)

    def _crear_paso3(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setSpacing(14)

        # ─ 1. Confirmación o rechazo de propuesta ─
        grp_conf = QGroupBox("A. Confirmación o Rechazo de Propuesta")
        lay_conf = QVBoxLayout(grp_conf)

        self.lbl_instruccion_p3 = QLabel(
            "Ejecute la inferencia en el Paso 2 para generar la propuesta y luego elija si la acepta o la rechaza."
        )
        self.lbl_instruccion_p3.setWordWrap(True)
        self.lbl_instruccion_p3.setStyleSheet("color: #475569; font-style: italic;")
        lay_conf.addWidget(self.lbl_instruccion_p3)

        fila_decision = QHBoxLayout()
        self.chk_acepta = QCheckBox("El cliente ACEPTA la propuesta")
        self.chk_acepta.stateChanged.connect(self._toggle_panel_rechazo)
        fila_decision.addWidget(self.chk_acepta)
        fila_decision.addStretch()
        lay_conf.addLayout(fila_decision)
        lay.addWidget(grp_conf)

        # ─ 2. Modificación por etiqueta al rechazar ─
        self.grp_modificacion = QGroupBox("B. Rechazo — Modificar Etiquetas o Quitar Componente")
        lay_mod = QFormLayout(self.grp_modificacion)
        lay_mod.setVerticalSpacing(10)

        self.lbl_aviso_modif = QLabel(
            "Propuesta rechazada: elija una nueva opción en los desplegables de cada etiqueta "
            "o seleccione '— Quitar componente —' como última opción."
        )
        self.lbl_aviso_modif.setWordWrap(True)
        self.lbl_aviso_modif.setStyleSheet(
            "color: #92400e; background: #fef3c7; border: 1px solid #fcd34d; "
            "border-radius: 4px; padding: 6px 10px;"
        )
        lay_mod.addRow(self.lbl_aviso_modif)

        self._cmb_componentes: dict[str, QComboBox] = {}
        for etiqueta in [
            "Recepción", "Entrada", "Plato Principal",
            "Postre", "Mesa Dulce", "Pata Flambeada", "Bebida",
        ]:
            cmb = QComboBox()
            cmb.addItem("(ejecutar inferencia primero)")
            self._cmb_componentes[etiqueta] = cmb
            lay_mod.addRow(f"{etiqueta}:", cmb)

        self.btn_aplicar_cambios = QPushButton("Aplicar cambios a la propuesta")
        self.btn_aplicar_cambios.setStyleSheet(
            "font-weight: bold; background: #d97706; color: white; border-radius: 5px;"
        )
        self.btn_aplicar_cambios.clicked.connect(self.aplicar_modificaciones_paso3)
        lay_mod.addRow(self.btn_aplicar_cambios)

        self.grp_modificacion.setVisible(True)
        lay.addWidget(self.grp_modificacion)

        # ─ 3. Contratación (aceptación, congelamiento precio, pago y modificación) ─
        grp_contr = QGroupBox("C. Contratación")
        lay_contr = QFormLayout(grp_contr)
        lay_contr.setVerticalSpacing(10)

        self.chk_congelar = QCheckBox("Congelamiento de precio acordado")
        self.cmb_estado_pago = QComboBox()
        self.cmb_estado_pago.addItems(["pendiente", "adelanto_realizado", "pago_confirmado"])

        self.chk_mod_contr = QCheckBox("Registrar modificación")
        self.chk_mod_contr.stateChanged.connect(self._toggle_tipo_mod)
        self.cmb_tipo_mod = QComboBox()
        self.cmb_tipo_mod.addItems(["menu", "bebidas"])
        self.cmb_tipo_mod.setEnabled(False)

        self.lbl_dias_antes = QLabel("—")
        self.lbl_dias_antes.setStyleSheet(
            "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
            "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
        )

        self.btn_confirmar_contratacion = QPushButton("Confirmar estado de contratación")
        self.btn_confirmar_contratacion.setStyleSheet(
            "font-weight: bold; background: #0f766e; color: white; border-radius: 5px;"
        )
        self.btn_confirmar_contratacion.clicked.connect(self.aplicar_contratacion_paso3)

        lay_contr.addRow(self.chk_congelar)
        lay_contr.addRow("Estado de pago:", self.cmb_estado_pago)
        lay_contr.addRow(self.chk_mod_contr)
        lay_contr.addRow("Tipo modificación:", self.cmb_tipo_mod)
        lay_contr.addRow("Días antes del evento:", self.lbl_dias_antes)
        lay_contr.addRow(self.btn_confirmar_contratacion)
        lay.addWidget(grp_contr)

        return w

    def _toggle_panel_rechazo(self, state):
        acepta = (state == Qt.CheckState.Checked.value)
        self.grp_modificacion.setVisible(not acepta)

    def _toggle_tipo_mod(self, state):
        self.cmb_tipo_mod.setEnabled(state == Qt.CheckState.Checked.value)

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
            "Bebida": (BebidasSeleccionadas, "bebida"),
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
            actual = (
                (sel[0].get("descripcion") or sel[0].get("detalle") or "")
                if sel else ""
            )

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

            if not opciones_unicas:
                opciones_unicas = [actual] if actual else ["(sin opciones disponibles)"]

            cmb.addItems(opciones_unicas)
            cmb.addItem(OPCION_QUITAR)

            if not sel:
                idx_quitar = cmb.findText(OPCION_QUITAR)
                if idx_quitar >= 0:
                    cmb.setCurrentIndex(idx_quitar)
            else:
                idx = cmb.findText(actual)
                if idx >= 0:
                    cmb.setCurrentIndex(idx)

            cmb.blockSignals(False)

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
            self.lbl_mes_inferido.setText("Fecha inválida (use AAAA-MM-DD)")
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #b91c1c; background: #fef2f2; "
                "border: 1px solid #fecaca; border-radius: 4px; padding: 4px 10px;"
            )

    # ── Navegación del asistente ─────────────────────────────

    def ir_a_paso(self, indice: int):
        indice = max(0, min(indice, 2))
        self.stack_pasos.setCurrentIndex(indice)
        self.lbl_paso.setText(self.TITULOS_PASOS[indice])
        self.btn_anterior.setEnabled(indice > 0)
        self.btn_continuar.setVisible(indice < 2)
        self.btn_evaluar.setVisible(indice == 1)
        if indice == 2:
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
            "font-weight: bold; background: #0284c7; color: white; border-radius: 5px;"
        )
        self.tabs.setStyleSheet("QTabWidget::pane { border: 2px solid #0284c7; border-radius: 4px; }")
        QTimer.singleShot(280, self._completar_inferencia_animada)

    def _completar_inferencia_animada(self):
        self.ejecutar_inferencia()
        self.tabs.setStyleSheet("QTabWidget::pane { border: 2px solid #16a34a; border-radius: 4px; }")
        self.btn_evaluar.setText("✓ Inferencia actualizada")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background: #15803d; color: white; border-radius: 5px;"
        )
        QTimer.singleShot(700, self._restaurar_boton_inferencia)

    def _restaurar_boton_inferencia(self):
        self.tabs.setStyleSheet("")
        self.btn_evaluar.setText("Ejecutar Inferencia")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background: #16a34a; color: white; border-radius: 5px;"
        )
        self.btn_evaluar.setEnabled(True)

    # ── Casos predefinidos ───────────────────────────────────

    def cargar_caso_base(self):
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
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(True)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(True)
        self.cmb_mod_bebidas.setCurrentText("libre")
        self.chk_acepta.setChecked(False)
        self.chk_congelar.setChecked(False)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    def cargar_caso_sin_fecha(self):
        self.cargar_caso_base()
        self.cmb_tipo_evento.setCurrentText("cumple_adulto")
        self.txt_fecha.setText("2027-10-12")
        self.spn_invitados.setValue(80)
        self.spn_presupuesto.setValue(2500000)
        self.cmb_disp_fecha.setCurrentIndex(2)

    def limpiar_formulario(self):
        self.txt_fecha.clear()
        self.spn_invitados.setValue(50)
        self.spn_inv_ninos.setValue(0)
        self.spn_inv_adultos.setValue(50)
        self.spn_presupuesto.setValue(2500000)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(False)
        self.chk_srv_completo.setChecked(False)
        self.cmb_modalidad_menu.setCurrentIndex(0)
        self.cmb_menu_especial.setCurrentIndex(0)
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(False)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(False)
        self.cmb_mod_bebidas.setCurrentIndex(0)
        self.chk_acepta.setChecked(False)
        self.chk_congelar.setChecked(False)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    # ── Ejecución del motor ──────────────────────────────────

    def _construir_y_correr_motor(self, tipo_evento: str, fecha_texto: str, mes_inferido: str,
                                  invitados: int, presupuesto: float | None = None, propuesta_forzada: str | None = None) -> MotorMenu:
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
            plato_solicitado="",
            menu_especial=menu_esp_sel,
        ))
        motor.declare(PedidoBebidas(
            modalidad=self.cmb_mod_bebidas.currentText(),
            preferencia="Sin preferencias particulares",
        ))
        if propuesta_forzada:
            motor.declare(PropuestaCateringSeleccionada(
                propuesta=propuesta_forzada,
                motivo=f"menú diferenciado ({propuesta_forzada})",
            ))

        disponible = float(self.spn_presupuesto.value()) if presupuesto is None else float(presupuesto)
        motor.declare(PresupuestoCliente(disponible=disponible))
        motor.declare(RespuestaCliente(acepta=False))
        motor.run()
        return motor

    def ejecutar_inferencia(self):
        fecha_texto = self.txt_fecha.text().strip()
        mes_inferido = self._inferir_mes_desde_fecha(fecha_texto)
        if not mes_inferido:
            QMessageBox.warning(
                self, "Fecha inválida",
                "Ingresá una fecha válida (AAAA-MM-DD, p.ej. 2027-07-15) para inferir el mes.",
            )
            return

        modalidad = self.cmb_modalidad_menu.currentText()
        tipo_evento = self.cmb_tipo_evento.currentText()
        inv_total = self.spn_invitados.value()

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

            self.lbl_instruccion_p3.setText(
                "Propuesta generada. Acepte o rechace la propuesta y gestione la contratación."
            )
            self.lbl_instruccion_p3.setStyleSheet("color: #166534; font-style: normal; font-weight: bold;")

        except Exception as exc:
            QMessageBox.critical(self, "Error al ejecutar el motor", str(exc))

    def aplicar_modificaciones_paso3(self):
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
            "Bebida": BebidasSeleccionadas,
        }

        motores_objetivo = (
            [m for m in (self._motor_ninos, self._motor_adultos) if m is not None]
            if self._es_diferenciado_activo
            else [self._ultimo_motor]
        )

        for motor in motores_objetivo:
            inv = next((f.get("invitados", 1) for f in motor.facts.values() if isinstance(f, Evento)), 1)
            for etiqueta, cmb in self._cmb_componentes.items():
                seleccion = cmb.currentText()
                if not seleccion or seleccion.startswith("("):
                    continue
                cls_fact = mapa_clases[etiqueta]
                hecho_actual = next((f for f in motor.facts.values() if isinstance(f, cls_fact)), None)

                if seleccion == OPCION_QUITAR:
                    if hecho_actual is not None:
                        motor.retract(hecho_actual)
                else:
                    if cls_fact is BebidasSeleccionadas:
                        if hecho_actual is not None:
                            motor.retract(hecho_actual)
                        motor.declare(BebidasSeleccionadas(detalle=f"{seleccion} (elegido por el cliente)"))
                    else:
                        if hecho_actual is not None:
                            costo_ant = float(hecho_actual.get("costo") or 0)
                            unit_ant = (costo_ant / inv) if inv > 0 else 2000.0
                            motor.modify(hecho_actual, descripcion=f"{seleccion} (elegido por el cliente)", costo=unit_ant * inv)

            # Recalcular totales de comida y presupuesto
            total_comida = 0.0
            for cls_c in (
                RecepcionSeleccionada, EntradaSeleccionada, PlatoPrincipalSeleccionado,
                PostreSeleccionado, MesaDulceSeleccionada, PataFlambeadaSeleccionada,
            ):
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
            for f_pt in list(motor.facts.values()):
                if isinstance(f_pt, PresupuestoTotalEstimado):
                    motor.modify(f_pt, importe=total_comida + costo_beb)
            for f_pf in list(motor.facts.values()):
                if isinstance(f_pf, PropuestaFinal):
                    motor.modify(f_pf, presupuesto_menu=total_comida, presupuesto_total=total_comida + costo_beb)

        if self._es_diferenciado_activo and self._motor_ninos and self._motor_adultos:
            self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
        else:
            hechos = list(self._ultimo_motor.facts.values())
            self._mostrar_resultados(self._ultimo_motor, hechos)

        QMessageBox.information(self, "Cambios aplicados", "La propuesta se actualizó con las opciones elegidas.")

    def aplicar_contratacion_paso3(self):
        if not self._ultimo_motor:
            QMessageBox.information(self, "Sin propuesta", "Primero ejecutá la inferencia en el Paso 2.")
            return

        acepta = self.chk_acepta.isChecked()
        congelar = self.chk_congelar.isChecked()
        estado_pago = self.cmb_estado_pago.currentText()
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
            motor.declare(RespuestaCliente(acepta=acepta))

            if acepta:
                motor.declare(EstadoProceso(propuesta_aceptada=True))
                for pf in list(motor.facts.values()):
                    if isinstance(pf, PropuestaFinal):
                        motor.modify(pf, aceptada=True)

            if congelar:
                motor.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=max(1, dias_antes // 30)))

            motor.declare(EstadoPago(estado=estado_pago))
            if acepta and estado_pago in ("adelanto_realizado", "pago_confirmado"):
                motor.declare(EstadoProceso(fecha_reservada=True))
            elif acepta:
                motor.declare(EstadoProceso(fecha_reservada=False))

            if self.chk_mod_contr.isChecked():
                motor.declare(ModificacionContratacion(
                    tipo_modificacion=self.cmb_tipo_mod.currentText(),
                    dias_antes_evento=dias_antes,
                ))
                if dias_antes < 30:
                    motor.declare(EstadoProceso(
                        recargo=f"aplicar recargo por modificación a {dias_antes} días del evento"
                    ))

        if self._es_diferenciado_activo and self._motor_ninos and self._motor_adultos:
            self._mostrar_resultados_diferenciados(self._motor_ninos, self._motor_adultos)
        else:
            hechos = list(self._ultimo_motor.facts.values())
            self._mostrar_resultados(self._ultimo_motor, hechos)

        estado_txt = "Propuesta ACEPTADA" if acepta else "Propuesta RECHAZADA"
        reserva_txt = "Fecha RESERVADA" if (acepta and estado_pago in ("adelanto_realizado", "pago_confirmado")) else "Fecha NO reservada"
        QMessageBox.information(self, "Contratación", f"{estado_txt}\n{reserva_txt}\nPago: {estado_pago}")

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
                lineas.append(f"  * {etiqueta}: [Retirado por ajuste o no incluido]")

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
            lineas.append("AJUSTES PRESUPUESTARIOS APLICADOS")
            for aj in ajustes_n:
                lineas.append(f"  ⚠ [Niños] {aj}")
            for aj in ajustes_a:
                lineas.append(f"  ⚠ [Adultos] {aj}")
            lineas.append("")

        self.txt_resumen.setPlainText("\n".join(lineas))
        hechos_adultos = list(motor_adultos.facts.values())
        self._mostrar_hechos_debug(hechos_adultos)
        self.vista_arbol.actualizar_arbol(hechos_adultos)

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
            self.txt_resumen.setPlainText("\n".join(lineas))
            self._mostrar_hechos_debug(hechos)
            self.vista_arbol.actualizar_arbol(hechos)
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
                lineas.append(f"- {etiqueta}: [Retirado por ajuste presupuestario o no incluido]")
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
            lineas.append("AJUSTES PRESUPUESTARIOS APLICADOS POR EL MOTOR")
            for aj in ajustes:
                lineas.append(f"  ⚠ {aj.get('modificaciones')}")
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

        lineas.append("→ Avance al Paso 3 para aceptar/rechazar y gestionar la contratación.")

        self.txt_resumen.setPlainText("\n".join(lineas))
        self._mostrar_hechos_debug(hechos)
        self.vista_arbol.actualizar_arbol(hechos)

    def _mostrar_hechos_debug(self, hechos):
        texto = "\n".join(f"[{idx}] {type(h).__name__}: {dict(h)}" for idx, h in enumerate(hechos))
        self.txt_hechos.setPlainText(texto)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    _aplicar_tema_blanco_estatico(app)
    ventana = VentanaSistemaExperto()
    ventana.show()
    sys.exit(app.exec())