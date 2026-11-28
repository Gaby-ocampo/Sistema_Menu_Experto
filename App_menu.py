import sys
from datetime import datetime
from PySide6.QtCore import Qt, QTimer, QPointF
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
    AdaptacionAlimentariaCombinada,
    AjustePresupuestario,
    AlternativaSinLactosa,
    AlternativaSinTACC,
    AlternativaVegana,
    AlternativaVegetariana,
    BebidasSeleccionadas,
    CantidadesEstimadas,
    ComponenteMenuRequerido,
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
        "inicial": ("#dbeafe", "#2563eb", "#1e3a8a"),
        "intermedio": ("#fef3c7", "#d97706", "#78350f"),
        "final": ("#dcfce7", "#16a34a", "#14532d"),
        "alerta": ("#fee2e2", "#dc2626", "#7f1d1d"),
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

        btn_zoom_out = QPushButton("Zoom -")
        btn_zoom_out.clicked.connect(lambda: self.view.scale(1 / 1.2, 1 / 1.2))
        barra.addWidget(btn_zoom_out)

        btn_zoom_in = QPushButton("Zoom +")
        btn_zoom_in.clicked.connect(lambda: self.view.scale(1.2, 1.2))
        barra.addWidget(btn_zoom_in)

        btn_ajustar = QPushButton("Ajustar vista")
        btn_ajustar.clicked.connect(self.ajustar_vista)
        barra.addWidget(btn_ajustar)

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
            ev_conf = disp[0].get("eventos_confirmados")
            col0.append(("disponibilidad", "DisponibilidadFecha", f"confirmados: {ev_conf}", "inicial", str(dict(disp[0]))))

        evs = obtener(Evento)
        if evs:
            e = evs[0]
            col0.append(("evento", "Evento", f"{e.get('tipo')} | {e.get('invitados')} inv. ({e.get('mes')})", "inicial", str(dict(e))))

        srvs = obtener(SolicitudServicios)
        if srvs:
            s = srvs[0]
            activos = [k.replace("servicio_", "") for k in ("servicio_comida", "servicio_bebidas", "servicio_completo") if s.get(k)]
            col0.append(("solicitud", "SolicitudServicios", ", ".join(activos) or "ninguno", "inicial", str(dict(s))))

        mod_m = obtener(ModalidadMenu)
        if mod_m:
            col0.append(("modalidad_menu", "ModalidadMenu", f"modalidad: {mod_m[0].get('modalidad')}", "inicial", str(dict(mod_m[0]))))

        restr = obtener(RestriccionAlimentaria)
        if restr:
            tipos = ", ".join(r.get("tipo", "") for r in restr)
            col0.append(("restricciones", "RestriccionAlimentaria", resumir(tipos), "inicial", "\n".join(str(dict(r)) for r in restr)))

        prefs = obtener(PreferenciasGastronomicas)
        if prefs:
            p = prefs[0]
            plato = p.get("plato_solicitado") or p.get("menu_especial") or p.get("preferencias") or "sin especificar"
            col0.append(("preferencias", "PreferenciasGastronomicas", resumir(plato), "inicial", str(dict(p))))

        ped_b = obtener(PedidoBebidas)
        if ped_b:
            col0.append(("pedido_bebidas", "PedidoBebidas", f"modalidad: {ped_b[0].get('modalidad')}", "inicial", str(dict(ped_b[0]))))

        pres_c = obtener(PresupuestoCliente)
        if pres_c:
            col0.append(("presupuesto_cliente", "PresupuestoCliente", f"${pres_c[0].get('disponible'):,.0f}", "inicial", str(dict(pres_c[0]))))

        resp_c = obtener(RespuestaCliente)
        if resp_c:
            col0.append(("respuesta_cliente", "RespuestaCliente", f"acepta: {'Sí' if resp_c[0].get('acepta') else 'No'}", "inicial", str(dict(resp_c[0]))))

        cong = obtener(CongelamientoPrecio)
        if cong:
            c = cong[0]
            col0.append(("congelamiento", "CongelamientoPrecio", f"acordado: {'Sí' if c.get('acordado') else 'No'} ({c.get('meses_anticipacion')}m)", "inicial", str(dict(c))))

        pago = obtener(EstadoPago)
        if pago:
            col0.append(("estado_pago", "EstadoPago", f"{pago[0].get('estado')}", "inicial", str(dict(pago[0]))))

        mod_c = obtener(ModificacionContratacion)
        if mod_c:
            mc = mod_c[0]
            col0.append(("modificacion", "ModificacionContratacion", f"{mc.get('tipo_modificacion')} ({mc.get('dias_antes_evento')}d)", "inicial", str(dict(mc))))

        # --- Columna 1: Intermedios (Análisis y Adaptación) ---
        estados = obtener(EstadoProceso)
        bloqueado_fecha = any(e.get("continuar_presupuesto") is False for e in estados)
        if estados:
            etiqueta_est = "FECHA NO DISPONIBLE" if bloqueado_fecha else "armado_menu=True"
            color_est = "alerta" if bloqueado_fecha else "intermedio"
            col1.append(("estado_proceso", "EstadoProceso", etiqueta_est, color_est, "\n".join(str(dict(e)) for e in estados)))

        srv_inc = obtener(ServicioIncluido)
        if srv_inc:
            col1.append(("servicios", f"ServicioIncluido ({len(srv_inc)})", resumir(", ".join(s.get("nombre", "") for s in srv_inc)), "intermedio", "\n".join(str(dict(s)) for s in srv_inc)))

        tipo_ev = obtener(TipoEventoIdentificado)
        if tipo_ev:
            col1.append(("tipo_evento", "TipoEventoIdentificado", f"{tipo_ev[0].get('tipo')}", "intermedio", str(dict(tipo_ev[0]))))

        inf_ev = obtener(InferenciaEvento)
        if inf_ev:
            col1.append(("inferencia_evento", "InferenciaEvento", f"cat: {inf_ev[0].get('categoria_predominante')}", "intermedio", str(dict(inf_ev[0]))))

        prop_cat = obtener(PropuestaCateringSeleccionada)
        if prop_cat:
            col1.append(("propuesta_catering", "PropuestaCatering", f"{prop_cat[0].get('propuesta')}", "intermedio", str(dict(prop_cat[0]))))

        temp = obtener(TemporadaClimatica)
        if temp:
            col1.append(("temporada", "TemporadaClimatica", f"temporada: {temp[0].get('temporada')}", "intermedio", str(dict(temp[0]))))

        alts = obtener(AlternativaVegana) + obtener(AlternativaVegetariana) + obtener(AlternativaSinTACC) + obtener(AlternativaSinLactosa)
        if alts:
            nombres_alt = ", ".join(type(a).__name__.replace("Alternativa", "") for a in alts)
            col1.append(("alternativas", f"Alternativas ({len(alts)})", resumir(nombres_alt), "intermedio", "\n".join(f"{type(a).__name__}: {dict(a)}" for a in alts)))

        crits = obtener(CriteriosAdaptacion)
        if crits:
            col1.append(("criterios", f"CriteriosAdaptacion ({len(crits)})", resumir(crits[0].get("criterio", "")), "intermedio", "\n".join(str(dict(c)) for c in crits)))

        mod_beb = obtener(ModalidadServicioBebidas)
        if mod_beb:
            col1.append(("mod_bebidas", "ModalidadServicioBebidas", f"{mod_beb[-1].get('modalidad')}", "intermedio", "\n".join(str(dict(m)) for m in mod_beb)))

        beb_sel = obtener(BebidasSeleccionadas)
        if beb_sel:
            col1.append(("bebidas_sel", f"BebidasSeleccionadas ({len(beb_sel)})", resumir(beb_sel[-1].get("detalle", "")), "intermedio", "\n".join(str(dict(b)) for b in beb_sel)))

        # --- Columna 2: Intermedios (Selección, Costos y Validación) ---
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
            col2.append(("componentes_menu", f"Componentes Menú ({len(comps_presentes)}/6)", resumir(desc), "intermedio", tip))

        c_comida = obtener(CostoTotalComida)
        if c_comida:
            col2.append(("costo_comida", "CostoTotalComida", f"${c_comida[0].get('importe'):,.0f}", "intermedio", str(dict(c_comida[0]))))

        c_beb = obtener(CostoBebidas)
        if c_beb:
            col2.append(("costo_bebidas", "CostoBebidas", f"${c_beb[0].get('importe'):,.0f}", "intermedio", str(dict(c_beb[0]))))

        p_est = obtener(PresupuestoTotalEstimado)
        if p_est:
            col2.append(("presupuesto_total", "PresupuestoTotalEstimado", f"${p_est[0].get('importe'):,.0f}", "intermedio", str(dict(p_est[0]))))

        val_alim = obtener(EstadoValidacionAlimentaria)
        if val_alim:
            col2.append(("val_alimentaria", "ValidaciónAlimentaria", f"válido: {'Sí' if val_alim[0].get('valido') else 'No'}", "intermedio", str(dict(val_alim[0]))))

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            col2.append(("ajustes", f"AjustePresupuestario ({len(ajustes)})", resumir(ajustes[-1].get("modificaciones", "")), "alerta", "\n".join(str(dict(a)) for a in ajustes)))

        val_pres = obtener(EstadoValidacionPresupuestaria)
        if val_pres:
            ok_pres = val_pres[0].get("valido") is True
            col2.append(("val_presupuestaria", "ValidaciónPresupuestaria", f"válido: {'Sí' if ok_pres else 'No'}", "intermedio" if ok_pres else "alerta", str(dict(val_pres[0]))))

        # --- Columna 3: Hechos Finales ---
        props = obtener(PropuestaFinal)
        if props:
            p = props[0]
            col3.append((
                "propuesta_final",
                "PropuestaFinal",
                f"${p.get('presupuesto_total'):,.0f} | Aceptada: {'Sí' if p.get('aceptada') else 'No'}",
                "final",
                str(dict(p)),
            ))

        acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
        recargos = [e.get("recargo") for e in estados if "recargo" in e]
        reservas = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]
        if bloqueado_fecha:
            col3.append(("resultado_final", "Resultado Final", "Bloqueado: fecha sin cupo", "alerta", "R3: 2 eventos confirmados"))
        elif val_pres and val_pres[0].get("valido") is False:
            col3.append(("resultado_final", "Resultado Final", "Presupuesto insuficiente", "alerta", "R32c: revisar plato o presupuesto"))
        elif acciones or recargos or reservas:
            res_txt = "Fecha reservada" if (reservas and reservas[-1]) else "Pendiente de seña"
            if recargos:
                res_txt += " (+recargo)"
            tip_res = "\n".join(acciones + recargos)
            col3.append(("resultado_final", "Contratación", res_txt, "final" if (reservas and reservas[-1]) else "intermedio", tip_res))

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
            ("solicitud", "servicios"),
            ("solicitud", "estado_proceso"),
            ("solicitud", "costo_bebidas"),
            ("evento", "tipo_evento"),
            ("evento", "temporada"),
            ("evento", "costo_comida"),
            ("evento", "costo_bebidas"),
            ("estado_proceso", "tipo_evento"),
            ("estado_proceso", "temporada"),
            ("estado_proceso", "componentes_menu"),
            ("estado_proceso", "resultado_final"),
            ("tipo_evento", "inferencia_evento"),
            ("tipo_evento", "bebidas_sel"),
            ("inferencia_evento", "criterios"),
            ("inferencia_evento", "propuesta_catering"),
            ("inferencia_evento", "componentes_menu"),
            ("propuesta_catering", "componentes_menu"),
            ("propuesta_catering", "bebidas_sel"),
            ("temporada", "criterios"),
            ("modalidad_menu", "criterios"),
            ("preferencias", "criterios"),
            ("preferencias", "propuesta_catering"),
            ("preferencias", "componentes_menu"),
            ("restricciones", "alternativas"),
            ("pedido_bebidas", "mod_bebidas"),
            ("pedido_bebidas", "bebidas_sel"),
            ("pedido_bebidas", "costo_bebidas"),
            ("componentes_menu", "costo_comida"),
            ("componentes_menu", "val_alimentaria"),
            ("componentes_menu", "presupuesto_total"),
            ("bebidas_sel", "presupuesto_total"),
            ("costo_comida", "presupuesto_total"),
            ("costo_bebidas", "presupuesto_total"),
            ("presupuesto_total", "ajustes"),
            ("presupuesto_total", "val_presupuestaria"),
            ("presupuesto_total", "propuesta_final"),
            ("presupuesto_cliente", "ajustes"),
            ("presupuesto_cliente", "val_presupuestaria"),
            ("presupuesto_cliente", "propuesta_final"),
            ("ajustes", "val_presupuestaria"),
            ("ajustes", "propuesta_final"),
            ("val_alimentaria", "propuesta_final"),
            ("val_presupuestaria", "propuesta_final"),
            ("val_presupuestaria", "resultado_final"),
            ("propuesta_final", "resultado_final"),
            ("respuesta_cliente", "propuesta_final"),
            ("respuesta_cliente", "resultado_final"),
            ("estado_pago", "resultado_final"),
            ("congelamiento", "resultado_final"),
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


class VentanaSistemaExperto(QMainWindow):
    TITULOS_PASOS = [
        "Paso 1 de 3 — Evento y Disponibilidad",
        "Paso 2 de 3 — Servicios, Menú y Restricciones",
        "Paso 3 de 3 — Bebidas, Presupuesto y Contratación",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema Experto de Eventos y Menú — Ingeniería del Conocimiento")
        self.resize(1300, 820)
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

        # Barra superior de acciones y casos rápidos
        barra_top = QHBoxLayout()
        lbl_titulo = QLabel("Configuración de Consulta e Inferencia")
        lbl_titulo.setStyleSheet("font-size: 19px; font-weight: bold; color: #0f172a;")
        barra_top.addWidget(lbl_titulo)
        barra_top.addStretch()

        btn_caso1 = QPushButton("Cargar Caso 1 (15 años)")
        btn_caso1.clicked.connect(self.cargar_caso_base)
        barra_top.addWidget(btn_caso1)

        btn_caso4 = QPushButton("Cargar Caso 4 (Sin fecha)")
        btn_caso4.clicked.connect(self.cargar_caso_sin_fecha)
        barra_top.addWidget(btn_caso4)

        btn_limpiar = QPushButton("Limpiar")
        btn_limpiar.clicked.connect(self.limpiar_formulario)
        barra_top.addWidget(btn_limpiar)

        layout_principal.addLayout(barra_top)

        # Splitter izquierdo (asistente por pasos) y derecho (salidas)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout_principal.addWidget(splitter)

        # --- PANEL IZQUIERDO (Asistente de 3 pasos) ---
        panel_izq = QWidget()
        layout_izq = QVBoxLayout(panel_izq)

        self.lbl_paso = QLabel(self.TITULOS_PASOS[0])
        self.lbl_paso.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #1d4ed8; "
            "background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 6px; padding: 8px 12px;"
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

        # Paso 1: Evento y disponibilidad
        grp_evento = QGroupBox("1. Evento y Disponibilidad")
        lay_ev = QFormLayout(grp_evento)
        lay_ev.setVerticalSpacing(12)
        self.cmb_tipo_evento = QComboBox()
        self.cmb_tipo_evento.addItems([
            "fiesta_15",
            "fiesta_18",
            "egresados",
            "casamiento",
            "cumple_adulto",
            "cumple_infantil",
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
        self.spn_invitados.setValue(100)

        self.cmb_disp_fecha = QComboBox()
        self.cmb_disp_fecha.addItem("0 confirmados (Disponible)", 0)
        self.cmb_disp_fecha.addItem("1 confirmado (Disponible)", 1)
        self.cmb_disp_fecha.addItem("2 confirmados (No disponible)", 2)

        lay_ev.addRow("Tipo de evento:", self.cmb_tipo_evento)
        lay_ev.addRow("Fecha (AAAA-MM-DD):", self.txt_fecha)
        lay_ev.addRow("Mes inferido:", self.lbl_mes_inferido)
        lay_ev.addRow("Cantidad de invitados:", self.spn_invitados)
        lay_ev.addRow("Eventos en la fecha:", self.cmb_disp_fecha)
        self.stack_pasos.addWidget(envolver_scroll(grp_evento))

        # Paso 2: Servicios, menú y restricciones
        grp_menu = QGroupBox("2. Servicios, Menú y Restricciones")
        lay_menu = QFormLayout(grp_menu)
        lay_menu.setVerticalSpacing(10)
        self.chk_srv_comida = QCheckBox("Servicio de comida")
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas = QCheckBox("Servicio de bebidas")
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo = QCheckBox("Servicio completo")

        self.cmb_modalidad_menu = QComboBox()
        self.cmb_modalidad_menu.addItems(["unificado", "diferenciado"])

        self.chk_vegana = QCheckBox("Vegana")
        self.chk_vegetariana = QCheckBox("Vegetariana")
        self.chk_celiaquia = QCheckBox("Celiaquía (Sin TACC)")
        self.chk_lactosa = QCheckBox("Intolerancia a la lactosa")

        self.txt_preferencias = QLineEdit()
        self.txt_plato = QLineEdit()
        self.txt_menu_especial = QLineEdit()

        lay_menu.addRow(self.chk_srv_comida)
        lay_menu.addRow(self.chk_srv_bebidas)
        lay_menu.addRow(self.chk_srv_completo)
        lay_menu.addRow("Modalidad de menú:", self.cmb_modalidad_menu)
        lay_menu.addRow("Restricciones:", self.chk_vegana)
        lay_menu.addRow("", self.chk_vegetariana)
        lay_menu.addRow("", self.chk_celiaquia)
        lay_menu.addRow("", self.chk_lactosa)
        lay_menu.addRow("Preferencias:", self.txt_preferencias)
        lay_menu.addRow("Plato solicitado:", self.txt_plato)
        lay_menu.addRow("Menú especial:", self.txt_menu_especial)
        self.stack_pasos.addWidget(envolver_scroll(grp_menu))

        # Paso 3: Bebidas, presupuesto y contratación
        grp_pres = QGroupBox("3. Bebidas, Presupuesto y Contratación")
        lay_pres = QFormLayout(grp_pres)
        lay_pres.setVerticalSpacing(10)

        self.cmb_mod_bebidas = QComboBox()
        self.cmb_mod_bebidas.addItems(["libre", "por_cantidad"])
        self.txt_pref_bebidas = QLineEdit("Sin preferencias particulares")

        self.spn_presupuesto = QDoubleSpinBox()
        self.spn_presupuesto.setRange(0, 1_000_000_000)
        self.spn_presupuesto.setDecimals(0)
        self.spn_presupuesto.setSingleStep(50000)
        self.spn_presupuesto.setValue(2500000)

        self.chk_acepta = QCheckBox("Cliente acepta la propuesta")
        self.chk_congelar = QCheckBox("Congelamiento de precio acordado")
        self.spn_meses_ant = QSpinBox()
        self.spn_meses_ant.setRange(0, 24)

        self.cmb_estado_pago = QComboBox()
        self.cmb_estado_pago.addItems(["pendiente", "adelanto_realizado", "pago_confirmado"])

        self.chk_mod_contr = QCheckBox("Registrar modificación de contratación")
        self.cmb_tipo_mod = QComboBox()
        self.cmb_tipo_mod.addItems(["menu", "bebidas"])
        self.txt_desc_mod = QLineEdit()
        self.spn_dias_antes = QSpinBox()
        self.spn_dias_antes.setRange(0, 365)
        self.spn_dias_antes.setValue(45)

        lay_pres.addRow("Modalidad bebidas:", self.cmb_mod_bebidas)
        lay_pres.addRow("Pref. bebidas:", self.txt_pref_bebidas)
        lay_pres.addRow("Presupuesto ($):", self.spn_presupuesto)
        lay_pres.addRow(self.chk_acepta)
        lay_pres.addRow(self.chk_congelar)
        lay_pres.addRow("Meses anticipación:", self.spn_meses_ant)
        lay_pres.addRow("Estado de pago:", self.cmb_estado_pago)
        lay_pres.addRow(self.chk_mod_contr)
        lay_pres.addRow("Tipo modificación:", self.cmb_tipo_mod)
        lay_pres.addRow("Detalle modif.:", self.txt_desc_mod)
        lay_pres.addRow("Días antes evento:", self.spn_dias_antes)
        self.stack_pasos.addWidget(envolver_scroll(grp_pres))

        # Barra de navegación del asistente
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

        # --- PANEL DERECHO (Resultados) ---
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
        splitter.setSizes([520, 780])

        self.ir_a_paso(0)

    MESES = (
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    )

    def _inferir_mes_desde_fecha(self, fecha_texto: str):
        texto = fecha_texto.strip()
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                dt = datetime.strptime(texto, fmt)
                return self.MESES[dt.month - 1]
            except ValueError:
                continue
        return None

    def _actualizar_mes_inferido(self, fecha_texto: str):
        mes = self._inferir_mes_desde_fecha(fecha_texto)
        if mes:
            self.lbl_mes_inferido.setText(mes)
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
                "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
            )
        else:
            self.lbl_mes_inferido.setText("Fecha inválida (use AAAA-MM-DD)")
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #b91c1c; background: #fef2f2; "
                "border: 1px solid #fecaca; border-radius: 4px; padding: 4px 10px;"
            )

    def iniciar_inferencia_animada(self):
        self.btn_evaluar.setEnabled(False)
        self.btn_evaluar.setText("⏳ Ejecutando inferencia...")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background: #0284c7; color: white; border-radius: 5px;"
        )
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #0284c7; border-radius: 4px; }")
        QTimer.singleShot(280, self._completar_inferencia_animada)

    def _completar_inferencia_animada(self):
        self.ejecutar_inferencia()
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #16a34a; border-radius: 4px; }")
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

    def ir_a_paso(self, indice: int):
        indice = max(0, min(indice, 2))
        self.stack_pasos.setCurrentIndex(indice)
        self.lbl_paso.setText(self.TITULOS_PASOS[indice])
        self.btn_anterior.setEnabled(indice > 0)
        self.btn_continuar.setVisible(indice < 2)
        self.btn_evaluar.setVisible(indice == 2)

    def paso_anterior(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() - 1)

    def paso_siguiente(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() + 1)

    def cargar_caso_base(self):
        self.cmb_tipo_evento.setCurrentText("fiesta_15")
        self.txt_fecha.setText("2027-07-15")
        self.spn_invitados.setValue(200)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo.setChecked(True)
        self.cmb_modalidad_menu.setCurrentText("unificado")
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(True)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(True)
        self.txt_preferencias.setText("Comida tradicional")
        self.txt_plato.setText("Asado")
        self.txt_menu_especial.setText("Tradicional")
        self.cmb_mod_bebidas.setCurrentText("libre")
        self.txt_pref_bebidas.setText("Sin preferencias particulares")
        self.spn_presupuesto.setValue(2500000)
        self.chk_acepta.setChecked(True)
        self.chk_congelar.setChecked(False)
        self.spn_meses_ant.setValue(0)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    def cargar_caso_sin_fecha(self):
        self.cargar_caso_base()
        self.cmb_tipo_evento.setCurrentText("cumple_adulto")
        self.txt_fecha.setText("2027-10-12")
        self.spn_invitados.setValue(80)
        self.cmb_disp_fecha.setCurrentIndex(2)

    def limpiar_formulario(self):
        self.txt_fecha.clear()
        self.spn_invitados.setValue(50)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(False)
        self.chk_srv_completo.setChecked(False)
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(False)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(False)
        self.txt_preferencias.clear()
        self.txt_plato.clear()
        self.txt_menu_especial.clear()
        self.txt_pref_bebidas.setText("Sin preferencias particulares")
        self.spn_presupuesto.setValue(1000000)
        self.chk_acepta.setChecked(False)
        self.chk_congelar.setChecked(False)
        self.spn_meses_ant.setValue(0)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    def ejecutar_inferencia(self):
        fecha_texto = self.txt_fecha.text().strip()
        mes_inferido = self._inferir_mes_desde_fecha(fecha_texto)
        if not mes_inferido:
            QMessageBox.warning(
                self,
                "Fecha inválida",
                "Ingresá una fecha válida (por ejemplo AAAA-MM-DD como 2027-07-15) para poder inferir el mes.",
            )
            return

        try:
            motor = MotorMenu()
            motor.reset()

            motor.declare(
                Evento(
                    tipo=self.cmb_tipo_evento.currentText(),
                    fecha=fecha_texto,
                    mes=mes_inferido,
                    invitados=self.spn_invitados.value(),
                )
            )
            motor.declare(
                DisponibilidadFecha(
                    eventos_confirmados=self.cmb_disp_fecha.currentData()
                )
            )
            motor.declare(
                SolicitudServicios(
                    servicio_comida=self.chk_srv_comida.isChecked(),
                    servicio_bebidas=self.chk_srv_bebidas.isChecked(),
                    servicio_completo=self.chk_srv_completo.isChecked(),
                )
            )
            motor.declare(ModalidadMenu(modalidad=self.cmb_modalidad_menu.currentText()))

            if self.chk_vegana.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="vegana"))
            if self.chk_vegetariana.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="vegetariana"))
            if self.chk_celiaquia.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="celiaquia"))
            if self.chk_lactosa.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="lactosa"))

            motor.declare(
                PreferenciasGastronomicas(
                    preferencias=self.txt_preferencias.text().strip(),
                    plato_solicitado=self.txt_plato.text().strip(),
                    menu_especial=self.txt_menu_especial.text().strip(),
                )
            )
            motor.declare(
                PedidoBebidas(
                    modalidad=self.cmb_mod_bebidas.currentText(),
                    preferencia=self.txt_pref_bebidas.text().strip() or "Sin preferencias particulares",
                )
            )
            motor.declare(PresupuestoCliente(disponible=self.spn_presupuesto.value()))
            motor.declare(RespuestaCliente(acepta=self.chk_acepta.isChecked()))
            motor.declare(
                CongelamientoPrecio(
                    acordado=self.chk_congelar.isChecked(),
                    meses_anticipacion=self.spn_meses_ant.value(),
                )
            )
            motor.declare(EstadoPago(estado=self.cmb_estado_pago.currentText()))

            if self.chk_mod_contr.isChecked():
                motor.declare(
                    ModificacionContratacion(
                        tipo_modificacion=self.cmb_tipo_mod.currentText(),
                        descripcion=self.txt_desc_mod.text().strip(),
                        dias_antes_evento=self.spn_dias_antes.value(),
                    )
                )

            motor.run()
            self._mostrar_resultados(motor)

        except Exception as exc:
            QMessageBox.critical(self, "Error al ejecutar el motor", str(exc))

    def _mostrar_resultados(self, motor: MotorMenu):
        hechos = list(motor.facts.values())

        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        lineas = []
        estados = obtener(EstadoProceso)

        if any(e.get("continuar_presupuesto") is False for e in estados):
            lineas.append("FECHA NO DISPONIBLE")
            lineas.append("Ya existen 2 eventos confirmados para la fecha solicitada.")
            self.txt_resumen.clear()
            self.txt_resumen.setPlainText("\n".join(lineas))
            self._mostrar_hechos_debug(hechos)
            self.vista_arbol.actualizar_arbol(hechos)
            return

        eventos = obtener(Evento)
        if eventos:
            ev = eventos[0]
            cat = obtener(InferenciaEvento)
            temp = obtener(TemporadaClimatica)
            lineas.append("DATOS DEL EVENTO")
            lineas.append(f"- Tipo: {ev.get('tipo')} | Fecha: {ev.get('fecha')} ({ev.get('mes')})")
            lineas.append(f"- Invitados: {ev.get('invitados')}")
            if cat:
                lineas.append(f"- Categoría predominante: {cat[0].get('categoria_predominante')}")
            if temp:
                lineas.append(f"- Temporada: {temp[0].get('temporada')}")
            lineas.append("")

        servicios = obtener(ServicioIncluido)
        if servicios:
            lineas.append("SERVICIOS INCLUIDOS")
            lineas.append("- " + ", ".join(s.get("nombre") for s in servicios))
            lineas.append("")

        prop_catering = obtener(PropuestaCateringSeleccionada)
        opcs_deducidas = obtener(OpcionesMenuDeducidas)
        if prop_catering or opcs_deducidas:
            lineas.append("OPCIONES DEDUCIDAS (menu_catering.csv)")
            if prop_catering:
                pc = prop_catering[0]
                lineas.append(f"- Propuesta seleccionada: {pc.get('propuesta')} ({pc.get('motivo')})")
            for o in opcs_deducidas:
                lineas.append(f"- {o.get('categoria')}: Recomendada -> {o.get('recomendada')} | Opciones: {o.get('opciones')}")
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
                lineas.append(f"- {etiqueta}: [Retirado / No incluido]")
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
        if mod_beb or c_beb:
            lineas.append("BEBIDAS")
            if mod_beb:
                lineas.append(f"- Modalidad: {mod_beb[-1].get('modalidad')} ({mod_beb[-1].get('detalle')})")
            for b in obtener(BebidasSeleccionadas):
                if b.get("detalle") != "Bebidas acordes al evento":
                    lineas.append(f"- Indicación: {b.get('detalle')}")
            if c_beb:
                lineas.append(f"- Costo bebidas: ${c_beb[0].get('importe'):,.0f}")
            lineas.append("")

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            lineas.append("AJUSTES PRESUPUESTARIOS")
            for aj in ajustes:
                lineas.append(f"- {aj.get('modificaciones')}")
            lineas.append("")

        lineas.append("PROPUESTA Y PRESUPUESTO")
        disponible = obtener(PresupuestoCliente)[0].get("disponible") if obtener(PresupuestoCliente) else 0
        propuestas = obtener(PropuestaFinal)
        if propuestas:
            p = propuestas[0]
            lineas.append(f"- Presupuesto disponible: ${disponible:,.0f}")
            lineas.append(f"- Subtotal comida: ${p.get('presupuesto_menu'):,.0f}")
            lineas.append(f"- Subtotal bebidas: ${p.get('presupuesto_bebidas'):,.0f}")
            lineas.append(f"- TOTAL FINAL: ${p.get('presupuesto_total'):,.0f}")
            lineas.append(f"- Aceptada: {'Sí' if p.get('aceptada') else 'No'}")
        else:
            val_pres = obtener(EstadoValidacionPresupuestaria)
            if val_pres and val_pres[0].get("valido") is False:
                est = obtener(PresupuestoTotalEstimado)
                total_est = est[0].get("importe") if est else 0
                lineas.append(
                    f"- Presupuesto insuficiente (Disponible: ${disponible:,.0f} | Mínimo estimado: ${total_est:,.0f})"
                )
            else:
                lineas.append("- No se generó propuesta final.")

        acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
        recargos = [e.get("recargo") for e in estados if "recargo" in e]
        reserva = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]
        if acciones or recargos or reserva:
            lineas.append("")
            lineas.append("CONTRATACIÓN")
            if reserva:
                lineas.append(f"- Fecha reservada: {'Sí' if reserva[-1] else 'No'}")
            for acc in acciones:
                lineas.append(f"- {acc}")
            for rec in recargos:
                lineas.append(f"- {rec}")

        self.txt_resumen.clear()
        self.txt_resumen.setPlainText("\n".join(lineas))
        self._mostrar_hechos_debug(hechos)
        self.vista_arbol.actualizar_arbol(hechos)

    def _mostrar_hechos_debug(self, hechos):
        hechos_dinamicos = [h for h in hechos if type(h).__name__ != "CatalogoMenuItem"]
        hechos_catalogo = [h for h in hechos if type(h).__name__ == "CatalogoMenuItem"]
        lineas_dbg = [f"[{idx}] {type(h).__name__}: {dict(h)}" for idx, h in enumerate(hechos_dinamicos)]
        if hechos_catalogo:
            lineas_dbg.append("")
            lineas_dbg.append(f"--- Catálogo menu_catering.csv ({len(hechos_catalogo)} ítems activos) ---")
            for idx, h in enumerate(hechos_catalogo):
                lineas_dbg.append(f"[cat:{idx}] {dict(h)}")
        texto_hechos = "\n".join(lineas_dbg)
        self.txt_hechos.clear()
        self.txt_hechos.setPlainText(texto_hechos)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    _aplicar_tema_blanco_estatico(app)
    ventana = VentanaSistemaExperto()
    ventana.show()
    sys.exit(app.exec())



def _aplicar_tema_blanco_estatico(app: QApplication | None = None):
    """Fuerza paleta clara y fondo blanco estático sin importar el tema de Windows."""
    instancia = app or QApplication.instance()
    if instancia is None:
        return
    instancia.setStyle("Fusion")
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
        "inicial": ("#dbeafe", "#2563eb", "#1e3a8a"),
        "intermedio": ("#fef3c7", "#d97706", "#78350f"),
        "final": ("#dcfce7", "#16a34a", "#14532d"),
        "alerta": ("#fee2e2", "#dc2626", "#7f1d1d"),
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

        btn_zoom_out = QPushButton("Zoom -")
        btn_zoom_out.clicked.connect(lambda: self.view.scale(1 / 1.2, 1 / 1.2))
        barra.addWidget(btn_zoom_out)

        btn_zoom_in = QPushButton("Zoom +")
        btn_zoom_in.clicked.connect(lambda: self.view.scale(1.2, 1.2))
        barra.addWidget(btn_zoom_in)

        btn_ajustar = QPushButton("Ajustar vista")
        btn_ajustar.clicked.connect(self.ajustar_vista)
        barra.addWidget(btn_ajustar)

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
            ev_conf = disp[0].get("eventos_confirmados")
            col0.append(("disponibilidad", "DisponibilidadFecha", f"confirmados: {ev_conf}", "inicial", str(dict(disp[0]))))

        evs = obtener(Evento)
        if evs:
            e = evs[0]
            col0.append(("evento", "Evento", f"{e.get('tipo')} | {e.get('invitados')} inv. ({e.get('mes')})", "inicial", str(dict(e))))

        srvs = obtener(SolicitudServicios)
        if srvs:
            s = srvs[0]
            activos = [k.replace("servicio_", "") for k in ("servicio_comida", "servicio_bebidas", "servicio_completo") if s.get(k)]
            col0.append(("solicitud", "SolicitudServicios", ", ".join(activos) or "ninguno", "inicial", str(dict(s))))

        mod_m = obtener(ModalidadMenu)
        if mod_m:
            col0.append(("modalidad_menu", "ModalidadMenu", f"modalidad: {mod_m[0].get('modalidad')}", "inicial", str(dict(mod_m[0]))))

        restr = obtener(RestriccionAlimentaria)
        if restr:
            tipos = ", ".join(r.get("tipo", "") for r in restr)
            col0.append(("restricciones", "RestriccionAlimentaria", resumir(tipos), "inicial", "\n".join(str(dict(r)) for r in restr)))

        prefs = obtener(PreferenciasGastronomicas)
        if prefs:
            p = prefs[0]
            plato = p.get("plato_solicitado") or p.get("menu_especial") or p.get("preferencias") or "sin especificar"
            col0.append(("preferencias", "PreferenciasGastronomicas", resumir(plato), "inicial", str(dict(p))))

        ped_b = obtener(PedidoBebidas)
        if ped_b:
            col0.append(("pedido_bebidas", "PedidoBebidas", f"modalidad: {ped_b[0].get('modalidad')}", "inicial", str(dict(ped_b[0]))))

        pres_c = obtener(PresupuestoCliente)
        if pres_c:
            col0.append(("presupuesto_cliente", "PresupuestoCliente", f"${pres_c[0].get('disponible'):,.0f}", "inicial", str(dict(pres_c[0]))))

        resp_c = obtener(RespuestaCliente)
        if resp_c:
            col0.append(("respuesta_cliente", "RespuestaCliente", f"acepta: {'Sí' if resp_c[0].get('acepta') else 'No'}", "inicial", str(dict(resp_c[0]))))

        cong = obtener(CongelamientoPrecio)
        if cong:
            c = cong[0]
            col0.append(("congelamiento", "CongelamientoPrecio", f"acordado: {'Sí' if c.get('acordado') else 'No'} ({c.get('meses_anticipacion')}m)", "inicial", str(dict(c))))

        pago = obtener(EstadoPago)
        if pago:
            col0.append(("estado_pago", "EstadoPago", f"{pago[0].get('estado')}", "inicial", str(dict(pago[0]))))

        mod_c = obtener(ModificacionContratacion)
        if mod_c:
            mc = mod_c[0]
            col0.append(("modificacion", "ModificacionContratacion", f"{mc.get('tipo_modificacion')} ({mc.get('dias_antes_evento')}d)", "inicial", str(dict(mc))))

        # --- Columna 1: Intermedios (Análisis y Adaptación) ---
        estados = obtener(EstadoProceso)
        bloqueado_fecha = any(e.get("continuar_presupuesto") is False for e in estados)
        if estados:
            etiqueta_est = "FECHA NO DISPONIBLE" if bloqueado_fecha else "armado_menu=True"
            color_est = "alerta" if bloqueado_fecha else "intermedio"
            col1.append(("estado_proceso", "EstadoProceso", etiqueta_est, color_est, "\n".join(str(dict(e)) for e in estados)))

        srv_inc = obtener(ServicioIncluido)
        if srv_inc:
            col1.append(("servicios", f"ServicioIncluido ({len(srv_inc)})", resumir(", ".join(s.get("nombre", "") for s in srv_inc)), "intermedio", "\n".join(str(dict(s)) for s in srv_inc)))

        tipo_ev = obtener(TipoEventoIdentificado)
        if tipo_ev:
            col1.append(("tipo_evento", "TipoEventoIdentificado", f"{tipo_ev[0].get('tipo')}", "intermedio", str(dict(tipo_ev[0]))))

        inf_ev = obtener(InferenciaEvento)
        if inf_ev:
            col1.append(("inferencia_evento", "InferenciaEvento", f"cat: {inf_ev[0].get('categoria_predominante')}", "intermedio", str(dict(inf_ev[0]))))

        prop_cat = obtener(PropuestaCateringSeleccionada)
        if prop_cat:
            col1.append(("propuesta_catering", "PropuestaCatering", f"{prop_cat[0].get('propuesta')}", "intermedio", str(dict(prop_cat[0]))))

        temp = obtener(TemporadaClimatica)
        if temp:
            col1.append(("temporada", "TemporadaClimatica", f"temporada: {temp[0].get('temporada')}", "intermedio", str(dict(temp[0]))))

        alts = obtener(AlternativaVegana) + obtener(AlternativaVegetariana) + obtener(AlternativaSinTACC) + obtener(AlternativaSinLactosa)
        if alts:
            nombres_alt = ", ".join(type(a).__name__.replace("Alternativa", "") for a in alts)
            col1.append(("alternativas", f"Alternativas ({len(alts)})", resumir(nombres_alt), "intermedio", "\n".join(f"{type(a).__name__}: {dict(a)}" for a in alts)))

        crits = obtener(CriteriosAdaptacion)
        if crits:
            col1.append(("criterios", f"CriteriosAdaptacion ({len(crits)})", resumir(crits[0].get("criterio", "")), "intermedio", "\n".join(str(dict(c)) for c in crits)))

        mod_beb = obtener(ModalidadServicioBebidas)
        if mod_beb:
            col1.append(("mod_bebidas", "ModalidadServicioBebidas", f"{mod_beb[-1].get('modalidad')}", "intermedio", "\n".join(str(dict(m)) for m in mod_beb)))

        beb_sel = obtener(BebidasSeleccionadas)
        if beb_sel:
            col1.append(("bebidas_sel", f"BebidasSeleccionadas ({len(beb_sel)})", resumir(beb_sel[-1].get("detalle", "")), "intermedio", "\n".join(str(dict(b)) for b in beb_sel)))

        # --- Columna 2: Intermedios (Selección, Costos y Validación) ---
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
            col2.append(("componentes_menu", f"Componentes Menú ({len(comps_presentes)}/6)", resumir(desc), "intermedio", tip))

        c_comida = obtener(CostoTotalComida)
        if c_comida:
            col2.append(("costo_comida", "CostoTotalComida", f"${c_comida[0].get('importe'):,.0f}", "intermedio", str(dict(c_comida[0]))))

        c_beb = obtener(CostoBebidas)
        if c_beb:
            col2.append(("costo_bebidas", "CostoBebidas", f"${c_beb[0].get('importe'):,.0f}", "intermedio", str(dict(c_beb[0]))))

        p_est = obtener(PresupuestoTotalEstimado)
        if p_est:
            col2.append(("presupuesto_total", "PresupuestoTotalEstimado", f"${p_est[0].get('importe'):,.0f}", "intermedio", str(dict(p_est[0]))))

        val_alim = obtener(EstadoValidacionAlimentaria)
        if val_alim:
            col2.append(("val_alimentaria", "ValidaciónAlimentaria", f"válido: {'Sí' if val_alim[0].get('valido') else 'No'}", "intermedio", str(dict(val_alim[0]))))

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            col2.append(("ajustes", f"AjustePresupuestario ({len(ajustes)})", resumir(ajustes[-1].get("modificaciones", "")), "alerta", "\n".join(str(dict(a)) for a in ajustes)))

        val_pres = obtener(EstadoValidacionPresupuestaria)
        if val_pres:
            ok_pres = val_pres[0].get("valido") is True
            col2.append(("val_presupuestaria", "ValidaciónPresupuestaria", f"válido: {'Sí' if ok_pres else 'No'}", "intermedio" if ok_pres else "alerta", str(dict(val_pres[0]))))

        # --- Columna 3: Hechos Finales ---
        props = obtener(PropuestaFinal)
        if props:
            p = props[0]
            col3.append((
                "propuesta_final",
                "PropuestaFinal",
                f"${p.get('presupuesto_total'):,.0f} | Aceptada: {'Sí' if p.get('aceptada') else 'No'}",
                "final",
                str(dict(p)),
            ))

        acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
        recargos = [e.get("recargo") for e in estados if "recargo" in e]
        reservas = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]
        if bloqueado_fecha:
            col3.append(("resultado_final", "Resultado Final", "Bloqueado: fecha sin cupo", "alerta", "R3: 2 eventos confirmados"))
        elif val_pres and val_pres[0].get("valido") is False:
            col3.append(("resultado_final", "Resultado Final", "Presupuesto insuficiente", "alerta", "R32c: revisar plato o presupuesto"))
        elif acciones or recargos or reservas:
            res_txt = "Fecha reservada" if (reservas and reservas[-1]) else "Pendiente de seña"
            if recargos:
                res_txt += " (+recargo)"
            tip_res = "\n".join(acciones + recargos)
            col3.append(("resultado_final", "Contratación", res_txt, "final" if (reservas and reservas[-1]) else "intermedio", tip_res))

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
            ("solicitud", "servicios"),
            ("solicitud", "estado_proceso"),
            ("solicitud", "costo_bebidas"),
            ("evento", "tipo_evento"),
            ("evento", "temporada"),
            ("evento", "costo_comida"),
            ("evento", "costo_bebidas"),
            ("estado_proceso", "tipo_evento"),
            ("estado_proceso", "temporada"),
            ("estado_proceso", "componentes_menu"),
            ("estado_proceso", "resultado_final"),
            ("tipo_evento", "inferencia_evento"),
            ("tipo_evento", "bebidas_sel"),
            ("inferencia_evento", "criterios"),
            ("inferencia_evento", "propuesta_catering"),
            ("inferencia_evento", "componentes_menu"),
            ("propuesta_catering", "componentes_menu"),
            ("propuesta_catering", "bebidas_sel"),
            ("temporada", "criterios"),
            ("modalidad_menu", "criterios"),
            ("preferencias", "criterios"),
            ("preferencias", "propuesta_catering"),
            ("preferencias", "componentes_menu"),
            ("restricciones", "alternativas"),
            ("pedido_bebidas", "mod_bebidas"),
            ("pedido_bebidas", "bebidas_sel"),
            ("pedido_bebidas", "costo_bebidas"),
            ("componentes_menu", "costo_comida"),
            ("componentes_menu", "val_alimentaria"),
            ("componentes_menu", "presupuesto_total"),
            ("bebidas_sel", "presupuesto_total"),
            ("costo_comida", "presupuesto_total"),
            ("costo_bebidas", "presupuesto_total"),
            ("presupuesto_total", "ajustes"),
            ("presupuesto_total", "val_presupuestaria"),
            ("presupuesto_total", "propuesta_final"),
            ("presupuesto_cliente", "ajustes"),
            ("presupuesto_cliente", "val_presupuestaria"),
            ("presupuesto_cliente", "propuesta_final"),
            ("ajustes", "val_presupuestaria"),
            ("ajustes", "propuesta_final"),
            ("val_alimentaria", "propuesta_final"),
            ("val_presupuestaria", "propuesta_final"),
            ("val_presupuestaria", "resultado_final"),
            ("propuesta_final", "resultado_final"),
            ("respuesta_cliente", "propuesta_final"),
            ("respuesta_cliente", "resultado_final"),
            ("estado_pago", "resultado_final"),
            ("congelamiento", "resultado_final"),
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


class VentanaSistemaExperto(QMainWindow):
    TITULOS_PASOS = [
        "Paso 1 de 3 — Evento y Disponibilidad",
        "Paso 2 de 3 — Servicios, Menú y Restricciones",
        "Paso 3 de 3 — Bebidas, Presupuesto y Contratación",
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema Experto de Eventos y Menú — Ingeniería del Conocimiento")
        self.resize(1300, 820)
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

        # Barra superior de acciones y casos rápidos
        barra_top = QHBoxLayout()
        lbl_titulo = QLabel("Configuración de Consulta e Inferencia")
        lbl_titulo.setStyleSheet("font-size: 19px; font-weight: bold; color: #0f172a;")
        barra_top.addWidget(lbl_titulo)
        barra_top.addStretch()

        btn_caso1 = QPushButton("Cargar Caso 1 (15 años)")
        btn_caso1.clicked.connect(self.cargar_caso_base)
        barra_top.addWidget(btn_caso1)

        btn_caso4 = QPushButton("Cargar Caso 4 (Sin fecha)")
        btn_caso4.clicked.connect(self.cargar_caso_sin_fecha)
        barra_top.addWidget(btn_caso4)

        btn_limpiar = QPushButton("Limpiar")
        btn_limpiar.clicked.connect(self.limpiar_formulario)
        barra_top.addWidget(btn_limpiar)

        layout_principal.addLayout(barra_top)

        # Splitter izquierdo (asistente por pasos) y derecho (salidas)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout_principal.addWidget(splitter)

        # --- PANEL IZQUIERDO (Asistente de 3 pasos) ---
        panel_izq = QWidget()
        layout_izq = QVBoxLayout(panel_izq)

        self.lbl_paso = QLabel(self.TITULOS_PASOS[0])
        self.lbl_paso.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #1d4ed8; "
            "background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 6px; padding: 8px 12px;"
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

        # Paso 1: Evento y disponibilidad
        grp_evento = QGroupBox("1. Evento y Disponibilidad")
        lay_ev = QFormLayout(grp_evento)
        lay_ev.setVerticalSpacing(12)
        self.cmb_tipo_evento = QComboBox()
        self.cmb_tipo_evento.addItems([
            "fiesta_15",
            "fiesta_18",
            "egresados",
            "casamiento",
            "cumple_adulto",
            "cumple_infantil",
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
        self.spn_invitados.setValue(100)

        self.cmb_disp_fecha = QComboBox()
        self.cmb_disp_fecha.addItem("0 confirmados (Disponible)", 0)
        self.cmb_disp_fecha.addItem("1 confirmado (Disponible)", 1)
        self.cmb_disp_fecha.addItem("2 confirmados (No disponible)", 2)

        lay_ev.addRow("Tipo de evento:", self.cmb_tipo_evento)
        lay_ev.addRow("Fecha (AAAA-MM-DD):", self.txt_fecha)
        lay_ev.addRow("Mes inferido:", self.lbl_mes_inferido)
        lay_ev.addRow("Cantidad de invitados:", self.spn_invitados)
        lay_ev.addRow("Eventos en la fecha:", self.cmb_disp_fecha)
        self.stack_pasos.addWidget(envolver_scroll(grp_evento))

        # Paso 2: Servicios, menú y restricciones
        grp_menu = QGroupBox("2. Servicios, Menú y Restricciones")
        lay_menu = QFormLayout(grp_menu)
        lay_menu.setVerticalSpacing(10)
        self.chk_srv_comida = QCheckBox("Servicio de comida")
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas = QCheckBox("Servicio de bebidas")
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo = QCheckBox("Servicio completo")

        self.cmb_modalidad_menu = QComboBox()
        self.cmb_modalidad_menu.addItems(["unificado", "diferenciado"])

        self.chk_vegana = QCheckBox("Vegana")
        self.chk_vegetariana = QCheckBox("Vegetariana")
        self.chk_celiaquia = QCheckBox("Celiaquía (Sin TACC)")
        self.chk_lactosa = QCheckBox("Intolerancia a la lactosa")

        self.txt_preferencias = QLineEdit()
        self.txt_plato = QLineEdit()
        self.txt_menu_especial = QLineEdit()

        lay_menu.addRow(self.chk_srv_comida)
        lay_menu.addRow(self.chk_srv_bebidas)
        lay_menu.addRow(self.chk_srv_completo)
        lay_menu.addRow("Modalidad de menú:", self.cmb_modalidad_menu)
        lay_menu.addRow("Restricciones:", self.chk_vegana)
        lay_menu.addRow("", self.chk_vegetariana)
        lay_menu.addRow("", self.chk_celiaquia)
        lay_menu.addRow("", self.chk_lactosa)
        lay_menu.addRow("Preferencias:", self.txt_preferencias)
        lay_menu.addRow("Plato solicitado:", self.txt_plato)
        lay_menu.addRow("Menú especial:", self.txt_menu_especial)
        self.stack_pasos.addWidget(envolver_scroll(grp_menu))

        # Paso 3: Bebidas, presupuesto y contratación
        grp_pres = QGroupBox("3. Bebidas, Presupuesto y Contratación")
        lay_pres = QFormLayout(grp_pres)
        lay_pres.setVerticalSpacing(10)

        self.cmb_mod_bebidas = QComboBox()
        self.cmb_mod_bebidas.addItems(["libre", "por_cantidad"])
        self.txt_pref_bebidas = QLineEdit("Sin preferencias particulares")

        self.spn_presupuesto = QDoubleSpinBox()
        self.spn_presupuesto.setRange(0, 1_000_000_000)
        self.spn_presupuesto.setDecimals(0)
        self.spn_presupuesto.setSingleStep(50000)
        self.spn_presupuesto.setValue(2500000)

        self.chk_acepta = QCheckBox("Cliente acepta la propuesta")
        self.chk_congelar = QCheckBox("Congelamiento de precio acordado")
        self.spn_meses_ant = QSpinBox()
        self.spn_meses_ant.setRange(0, 24)

        self.cmb_estado_pago = QComboBox()
        self.cmb_estado_pago.addItems(["pendiente", "adelanto_realizado", "pago_confirmado"])

        self.chk_mod_contr = QCheckBox("Registrar modificación de contratación")
        self.cmb_tipo_mod = QComboBox()
        self.cmb_tipo_mod.addItems(["menu", "bebidas"])
        self.txt_desc_mod = QLineEdit()
        self.spn_dias_antes = QSpinBox()
        self.spn_dias_antes.setRange(0, 365)
        self.spn_dias_antes.setValue(45)

        lay_pres.addRow("Modalidad bebidas:", self.cmb_mod_bebidas)
        lay_pres.addRow("Pref. bebidas:", self.txt_pref_bebidas)
        lay_pres.addRow("Presupuesto ($):", self.spn_presupuesto)
        lay_pres.addRow(self.chk_acepta)
        lay_pres.addRow(self.chk_congelar)
        lay_pres.addRow("Meses anticipación:", self.spn_meses_ant)
        lay_pres.addRow("Estado de pago:", self.cmb_estado_pago)
        lay_pres.addRow(self.chk_mod_contr)
        lay_pres.addRow("Tipo modificación:", self.cmb_tipo_mod)
        lay_pres.addRow("Detalle modif.:", self.txt_desc_mod)
        lay_pres.addRow("Días antes evento:", self.spn_dias_antes)
        self.stack_pasos.addWidget(envolver_scroll(grp_pres))

        # Barra de navegación del asistente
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

        # --- PANEL DERECHO (Resultados) ---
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
        splitter.setSizes([520, 780])

        self.ir_a_paso(0)

    MESES = (
        "enero", "febrero", "marzo", "abril", "mayo", "junio",
        "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
    )

    def _inferir_mes_desde_fecha(self, fecha_texto: str):
        texto = fecha_texto.strip()
        for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                dt = datetime.strptime(texto, fmt)
                return self.MESES[dt.month - 1]
            except ValueError:
                continue
        return None

    def _actualizar_mes_inferido(self, fecha_texto: str):
        mes = self._inferir_mes_desde_fecha(fecha_texto)
        if mes:
            self.lbl_mes_inferido.setText(mes)
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #1d4ed8; background: #eff6ff; "
                "border: 1px solid #bfdbfe; border-radius: 4px; padding: 4px 10px;"
            )
        else:
            self.lbl_mes_inferido.setText("Fecha inválida (use AAAA-MM-DD)")
            self.lbl_mes_inferido.setStyleSheet(
                "font-weight: bold; color: #b91c1c; background: #fef2f2; "
                "border: 1px solid #fecaca; border-radius: 4px; padding: 4px 10px;"
            )

    def iniciar_inferencia_animada(self):
        self.btn_evaluar.setEnabled(False)
        self.btn_evaluar.setText("⏳ Ejecutando inferencia...")
        self.btn_evaluar.setStyleSheet(
            "font-weight: bold; background: #0284c7; color: white; border-radius: 5px;"
        )
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #0284c7; border-radius: 4px; }")
        QTimer.singleShot(280, self._completar_inferencia_animada)

    def _completar_inferencia_animada(self):
        self.ejecutar_inferencia()
        self.tabs.setStyleSheet("QTabWidget::pane { background-color: #ffffff; border: 2px solid #16a34a; border-radius: 4px; }")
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

    def ir_a_paso(self, indice: int):
        indice = max(0, min(indice, 2))
        self.stack_pasos.setCurrentIndex(indice)
        self.lbl_paso.setText(self.TITULOS_PASOS[indice])
        self.btn_anterior.setEnabled(indice > 0)
        self.btn_continuar.setVisible(indice < 2)
        self.btn_evaluar.setVisible(indice == 2)

    def paso_anterior(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() - 1)

    def paso_siguiente(self):
        self.ir_a_paso(self.stack_pasos.currentIndex() + 1)

    def cargar_caso_base(self):
        self.cmb_tipo_evento.setCurrentText("fiesta_15")
        self.txt_fecha.setText("2027-07-15")
        self.spn_invitados.setValue(200)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(True)
        self.chk_srv_completo.setChecked(True)
        self.cmb_modalidad_menu.setCurrentText("unificado")
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(True)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(True)
        self.txt_preferencias.setText("Comida tradicional")
        self.txt_plato.setText("Asado")
        self.txt_menu_especial.setText("Tradicional")
        self.cmb_mod_bebidas.setCurrentText("libre")
        self.txt_pref_bebidas.setText("Sin preferencias particulares")
        self.spn_presupuesto.setValue(2500000)
        self.chk_acepta.setChecked(True)
        self.chk_congelar.setChecked(False)
        self.spn_meses_ant.setValue(0)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    def cargar_caso_sin_fecha(self):
        self.cargar_caso_base()
        self.cmb_tipo_evento.setCurrentText("cumple_adulto")
        self.txt_fecha.setText("2027-10-12")
        self.spn_invitados.setValue(80)
        self.cmb_disp_fecha.setCurrentIndex(2)

    def limpiar_formulario(self):
        self.txt_fecha.clear()
        self.spn_invitados.setValue(50)
        self.cmb_disp_fecha.setCurrentIndex(0)
        self.chk_srv_comida.setChecked(True)
        self.chk_srv_bebidas.setChecked(False)
        self.chk_srv_completo.setChecked(False)
        self.chk_vegana.setChecked(False)
        self.chk_vegetariana.setChecked(False)
        self.chk_celiaquia.setChecked(False)
        self.chk_lactosa.setChecked(False)
        self.txt_preferencias.clear()
        self.txt_plato.clear()
        self.txt_menu_especial.clear()
        self.txt_pref_bebidas.setText("Sin preferencias particulares")
        self.spn_presupuesto.setValue(1000000)
        self.chk_acepta.setChecked(False)
        self.chk_congelar.setChecked(False)
        self.spn_meses_ant.setValue(0)
        self.cmb_estado_pago.setCurrentText("pendiente")
        self.chk_mod_contr.setChecked(False)
        self.ir_a_paso(0)

    def ejecutar_inferencia(self):
        fecha_texto = self.txt_fecha.text().strip()
        mes_inferido = self._inferir_mes_desde_fecha(fecha_texto)
        if not mes_inferido:
            QMessageBox.warning(
                self,
                "Fecha inválida",
                "Ingresá una fecha válida (por ejemplo AAAA-MM-DD como 2027-07-15) para poder inferir el mes.",
            )
            return

        try:
            motor = MotorMenu()
            motor.reset()

            motor.declare(
                Evento(
                    tipo=self.cmb_tipo_evento.currentText(),
                    fecha=fecha_texto,
                    mes=mes_inferido,
                    invitados=self.spn_invitados.value(),
                )
            )
            motor.declare(
                DisponibilidadFecha(
                    eventos_confirmados=self.cmb_disp_fecha.currentData()
                )
            )
            motor.declare(
                SolicitudServicios(
                    servicio_comida=self.chk_srv_comida.isChecked(),
                    servicio_bebidas=self.chk_srv_bebidas.isChecked(),
                    servicio_completo=self.chk_srv_completo.isChecked(),
                )
            )
            motor.declare(ModalidadMenu(modalidad=self.cmb_modalidad_menu.currentText()))

            if self.chk_vegana.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="vegana"))
            if self.chk_vegetariana.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="vegetariana"))
            if self.chk_celiaquia.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="celiaquia"))
            if self.chk_lactosa.isChecked():
                motor.declare(RestriccionAlimentaria(tipo="lactosa"))

            motor.declare(
                PreferenciasGastronomicas(
                    preferencias=self.txt_preferencias.text().strip(),
                    plato_solicitado=self.txt_plato.text().strip(),
                    menu_especial=self.txt_menu_especial.text().strip(),
                )
            )
            motor.declare(
                PedidoBebidas(
                    modalidad=self.cmb_mod_bebidas.currentText(),
                    preferencia=self.txt_pref_bebidas.text().strip() or "Sin preferencias particulares",
                )
            )
            motor.declare(PresupuestoCliente(disponible=self.spn_presupuesto.value()))
            motor.declare(RespuestaCliente(acepta=self.chk_acepta.isChecked()))
            motor.declare(
                CongelamientoPrecio(
                    acordado=self.chk_congelar.isChecked(),
                    meses_anticipacion=self.spn_meses_ant.value(),
                )
            )
            motor.declare(EstadoPago(estado=self.cmb_estado_pago.currentText()))

            if self.chk_mod_contr.isChecked():
                motor.declare(
                    ModificacionContratacion(
                        tipo_modificacion=self.cmb_tipo_mod.currentText(),
                        descripcion=self.txt_desc_mod.text().strip(),
                        dias_antes_evento=self.spn_dias_antes.value(),
                    )
                )

            motor.run()
            self._mostrar_resultados(motor)

        except Exception as exc:
            QMessageBox.critical(self, "Error al ejecutar el motor", str(exc))

    def _mostrar_resultados(self, motor: MotorMenu):
        hechos = list(motor.facts.values())

        def obtener(clase):
            return [h for h in hechos if isinstance(h, clase)]

        lineas = []
        estados = obtener(EstadoProceso)

        if any(e.get("continuar_presupuesto") is False for e in estados):
            lineas.append("FECHA NO DISPONIBLE")
            lineas.append("Ya existen 2 eventos confirmados para la fecha solicitada.")
            self.txt_resumen.clear()
            self.txt_resumen.setPlainText("\n".join(lineas))
            self._mostrar_hechos_debug(hechos)
            self.vista_arbol.actualizar_arbol(hechos)
            return

        eventos = obtener(Evento)
        if eventos:
            ev = eventos[0]
            cat = obtener(InferenciaEvento)
            temp = obtener(TemporadaClimatica)
            lineas.append("DATOS DEL EVENTO")
            lineas.append(f"- Tipo: {ev.get('tipo')} | Fecha: {ev.get('fecha')} ({ev.get('mes')})")
            lineas.append(f"- Invitados: {ev.get('invitados')}")
            if cat:
                lineas.append(f"- Categoría predominante: {cat[0].get('categoria_predominante')}")
            if temp:
                lineas.append(f"- Temporada: {temp[0].get('temporada')}")
            lineas.append("")

        servicios = obtener(ServicioIncluido)
        if servicios:
            lineas.append("SERVICIOS INCLUIDOS")
            lineas.append("- " + ", ".join(s.get("nombre") for s in servicios))
            lineas.append("")

        prop_catering = obtener(PropuestaCateringSeleccionada)
        opcs_deducidas = obtener(OpcionesMenuDeducidas)
        if prop_catering or opcs_deducidas:
            lineas.append("OPCIONES DEDUCIDAS (menu_catering.csv)")
            if prop_catering:
                pc = prop_catering[0]
                lineas.append(f"- Propuesta seleccionada: {pc.get('propuesta')} ({pc.get('motivo')})")
            for o in opcs_deducidas:
                lineas.append(f"- {o.get('categoria')}: Recomendada -> {o.get('recomendada')} | Opciones: {o.get('opciones')}")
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
                lineas.append(f"- {etiqueta}: [Retirado / No incluido]")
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
        if mod_beb or c_beb:
            lineas.append("BEBIDAS")
            if mod_beb:
                lineas.append(f"- Modalidad: {mod_beb[-1].get('modalidad')} ({mod_beb[-1].get('detalle')})")
            for b in obtener(BebidasSeleccionadas):
                if b.get("detalle") != "Bebidas acordes al evento":
                    lineas.append(f"- Indicación: {b.get('detalle')}")
            if c_beb:
                lineas.append(f"- Costo bebidas: ${c_beb[0].get('importe'):,.0f}")
            lineas.append("")

        ajustes = obtener(AjustePresupuestario)
        if ajustes:
            lineas.append("AJUSTES PRESUPUESTARIOS")
            for aj in ajustes:
                lineas.append(f"- {aj.get('modificaciones')}")
            lineas.append("")

        lineas.append("PROPUESTA Y PRESUPUESTO")
        disponible = obtener(PresupuestoCliente)[0].get("disponible") if obtener(PresupuestoCliente) else 0
        propuestas = obtener(PropuestaFinal)
        if propuestas:
            p = propuestas[0]
            lineas.append(f"- Presupuesto disponible: ${disponible:,.0f}")
            lineas.append(f"- Subtotal comida: ${p.get('presupuesto_menu'):,.0f}")
            lineas.append(f"- Subtotal bebidas: ${p.get('presupuesto_bebidas'):,.0f}")
            lineas.append(f"- TOTAL FINAL: ${p.get('presupuesto_total'):,.0f}")
            lineas.append(f"- Aceptada: {'Sí' if p.get('aceptada') else 'No'}")
        else:
            val_pres = obtener(EstadoValidacionPresupuestaria)
            if val_pres and val_pres[0].get("valido") is False:
                est = obtener(PresupuestoTotalEstimado)
                total_est = est[0].get("importe") if est else 0
                lineas.append(
                    f"- Presupuesto insuficiente (Disponible: ${disponible:,.0f} | Mínimo estimado: ${total_est:,.0f})"
                )
            else:
                lineas.append("- No se generó propuesta final.")

        acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
        recargos = [e.get("recargo") for e in estados if "recargo" in e]
        reserva = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]
        if acciones or recargos or reserva:
            lineas.append("")
            lineas.append("CONTRATACIÓN")
            if reserva:
                lineas.append(f"- Fecha reservada: {'Sí' if reserva[-1] else 'No'}")
            for acc in acciones:
                lineas.append(f"- {acc}")
            for rec in recargos:
                lineas.append(f"- {rec}")

        self.txt_resumen.clear()
        self.txt_resumen.setPlainText("\n".join(lineas))
        self._mostrar_hechos_debug(hechos)
        self.vista_arbol.actualizar_arbol(hechos)

    def _mostrar_hechos_debug(self, hechos):
        hechos_dinamicos = [h for h in hechos if type(h).__name__ != "CatalogoMenuItem"]
        hechos_catalogo = [h for h in hechos if type(h).__name__ == "CatalogoMenuItem"]
        lineas_dbg = [f"[{idx}] {type(h).__name__}: {dict(h)}" for idx, h in enumerate(hechos_dinamicos)]
        if hechos_catalogo:
            lineas_dbg.append("")
            lineas_dbg.append(f"--- Catálogo menu_catering.csv ({len(hechos_catalogo)} ítems activos) ---")
            for idx, h in enumerate(hechos_catalogo):
                lineas_dbg.append(f"[cat:{idx}] {dict(h)}")
        texto_hechos = "\n".join(lineas_dbg)
        self.txt_hechos.clear()
        self.txt_hechos.setPlainText(texto_hechos)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    _aplicar_tema_blanco_estatico(app)
    ventana = VentanaSistemaExperto()
    ventana.show()
    sys.exit(app.exec())