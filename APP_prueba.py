import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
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
    CriteriosAdaptacion,
    DisponibilidadFecha,
    EntradaSeleccionada,
    EstadoPago,
    EstadoProceso,
    EstadoValidacionPresupuestaria,
    Evento,
    InferenciaEvento,
    MesaDulceSeleccionada,
    ModalidadMenu,
    ModalidadServicioBebidas,
    ModificacionContratacion,
    MotorMenu,
    PataFlambeadaSeleccionada,
    PedidoBebidas,
    PlatoPrincipalSeleccionado,
    PostreSeleccionado,
    PreferenciasGastronomicas,
    PresupuestoCliente,
    PresupuestoTotalEstimado,
    PropuestaFinal,
    RecepcionSeleccionada,
    RespuestaCliente,
    RestriccionAlimentaria,
    ServicioIncluido,
    SolicitudServicios,
    TemporadaClimatica,
)


class VentanaSistemaExperto(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema Experto de Eventos y Menú — Ingeniería del Conocimiento")
        self.resize(1180, 760)
        self._construir_ui()
        self.cargar_caso_base()

    def _construir_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout_principal = QVBoxLayout(central)

        # Barra superior de acciones y casos rápidos
        barra_top = QHBoxLayout()
        lbl_titulo = QLabel("Configuración de Consulta e Inferencia")
        lbl_titulo.setStyleSheet("font-size: 16px; font-weight: bold;")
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

        self.btn_evaluar = QPushButton("Ejecutar Inferencia")
        self.btn_evaluar.setStyleSheet("font-weight: bold; padding: 6px 14px;")
        self.btn_evaluar.clicked.connect(self.ejecutar_inferencia)
        barra_top.addWidget(self.btn_evaluar)

        layout_principal.addLayout(barra_top)

        # Splitter izquierdo (entradas) y derecho (salidas)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout_principal.addWidget(splitter)

        # --- PANEL IZQUIERDO (Scrollable) ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        panel_izq = QWidget()
        form_layout = QVBoxLayout(panel_izq)

        # Grupo 1: Evento y disponibilidad
        grp_evento = QGroupBox("1. Evento y Disponibilidad")
        lay_ev = QFormLayout(grp_evento)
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
        self.cmb_mes = QComboBox()
        self.cmb_mes.addItems([
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
        ])
        self.spn_invitados = QSpinBox()
        self.spn_invitados.setRange(1, 5000)
        self.spn_invitados.setValue(100)

        self.cmb_disp_fecha = QComboBox()
        self.cmb_disp_fecha.addItem("0 confirmados (Disponible)", 0)
        self.cmb_disp_fecha.addItem("1 confirmado (Disponible)", 1)
        self.cmb_disp_fecha.addItem("2 confirmados (No disponible)", 2)

        lay_ev.addRow("Tipo de evento:", self.cmb_tipo_evento)
        lay_ev.addRow("Fecha (AAAA-MM-DD):", self.txt_fecha)
        lay_ev.addRow("Mes:", self.cmb_mes)
        lay_ev.addRow("Cantidad de invitados:", self.spn_invitados)
        lay_ev.addRow("Eventos en la fecha:", self.cmb_disp_fecha)
        form_layout.addWidget(grp_evento)

        # Grupo 2: Servicios, menú y restricciones
        grp_menu = QGroupBox("2. Servicios, Menú y Restricciones")
        lay_menu = QFormLayout(grp_menu)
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
        form_layout.addWidget(grp_menu)

        # Grupo 3: Bebidas, presupuesto y contratación
        grp_pres = QGroupBox("3. Bebidas, Presupuesto y Contratación")
        lay_pres = QFormLayout(grp_pres)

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
        form_layout.addWidget(grp_pres)

        scroll.setWidget(panel_izq)
        splitter.addWidget(scroll)

        # --- PANEL DERECHO (Resultados) ---
        tabs = QTabWidget()
        self.txt_resumen = QTextEdit()
        self.txt_resumen.setReadOnly(True)
        self.txt_hechos = QTextEdit()
        self.txt_hechos.setReadOnly(True)

        tabs.addTab(self.txt_resumen, "Resumen de Propuesta")
        tabs.addTab(self.txt_hechos, "Hechos en Memoria (Depuración)")
        splitter.addWidget(tabs)
        splitter.setSizes([470, 710])

    def cargar_caso_base(self):
        self.cmb_tipo_evento.setCurrentText("fiesta_15")
        self.txt_fecha.setText("2027-07-15")
        self.cmb_mes.setCurrentText("julio")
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

    def cargar_caso_sin_fecha(self):
        self.cargar_caso_base()
        self.cmb_tipo_evento.setCurrentText("cumple_adulto")
        self.txt_fecha.setText("2027-10-12")
        self.cmb_mes.setCurrentText("octubre")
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

    def ejecutar_inferencia(self):
        try:
            motor = MotorMenu()
            motor.reset()

            motor.declare(
                Evento(
                    tipo=self.cmb_tipo_evento.currentText(),
                    fecha=self.txt_fecha.text().strip(),
                    mes=self.cmb_mes.currentText(),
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
            self.txt_resumen.setPlainText("\n".join(lineas))
            self._mostrar_hechos_debug(hechos)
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

        self.txt_resumen.setPlainText("\n".join(lineas))
        self._mostrar_hechos_debug(hechos)

    def _mostrar_hechos_debug(self, hechos):
        texto_hechos = "\n".join(f"[{idx}] {type(h).__name__}: {dict(h)}" for idx, h in enumerate(hechos))
        self.txt_hechos.setPlainText(texto_hechos)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    ventana = VentanaSistemaExperto()
    ventana.show()
    sys.exit(app.exec())