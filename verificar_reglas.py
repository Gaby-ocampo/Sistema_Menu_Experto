"""Script de verificación sin interfaz gráfica para los escenarios (a) hasta (h)."""

import os
from datetime import date, datetime, timedelta

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from Motor_menu import (
    AdaptacionAlimentariaCombinada,
    CongelamientoPrecio,
    DisponibilidadFecha,
    EntradaSeleccionada,
    EstadoPago,
    EstadoProceso,
    EstadoValidacionAlimentaria,
    Evento,
    INCOMPATIBILIDADES_RESTRICCION,
    MesaDulceSeleccionada,
    ModalidadMenu,
    ModificacionContratacion,
    MotorMenu,
    PataFlambeadaSeleccionada,
    PedidoBebidas,
    PlatoPrincipalSeleccionado,
    PostreSeleccionado,
    PreferenciasGastronomicas,
    PresupuestoCliente,
    PropuestaFinal,
    RecepcionSeleccionada,
    RespuestaCliente,
    RestriccionAlimentaria,
    SolicitudCambioEtiqueta,
    SolicitudServicios,
    TemporadaClimatica,
    _normalizar_texto,
)


def _nombres_reglas(motor: MotorMenu) -> list[str]:
    return [linea.split(" → ", 1)[0].split("] ", 1)[-1] for linea in motor._traza_reglas]


def _imprimir_traza(titulo: str, motor: MotorMenu):
    print(f"\n=== {titulo} ===")
    for linea in motor._traza_reglas:
        print(" ", linea)


def _crear_motor_base(
    tipo="fiesta_15",
    fecha="2027-07-15",
    mes="julio",
    invitados=200,
    presupuesto=2_500_000,
    eventos_confirmados=0,
    comida=True,
    bebidas=True,
    completo=True,
    plato_solicitado="",
    pref_bebidas="Sin preferencias particulares",
    restricciones=(),
    dias_antes_evento=None,
) -> MotorMenu:
    if dias_antes_evento is None:
        dt = datetime.strptime(fecha, "%Y-%m-%d").date()
        dias_antes_evento = max(0, (dt - date.today()).days)

    m = MotorMenu()
    m.reset()
    m.declare(Evento(
        tipo=tipo,
        fecha=fecha,
        mes=mes,
        invitados=invitados,
        dias_antes_evento=dias_antes_evento,
    ))
    m.declare(DisponibilidadFecha(eventos_confirmados=eventos_confirmados))
    m.declare(SolicitudServicios(
        servicio_comida=comida,
        servicio_bebidas=bebidas,
        servicio_completo=completo,
    ))
    m.declare(ModalidadMenu(modalidad="unificado"))
    for r in restricciones:
        m.declare(RestriccionAlimentaria(tipo=r))
    m.declare(PreferenciasGastronomicas(
        preferencias="",
        plato_solicitado=plato_solicitado,
        menu_especial="",
    ))
    m.declare(PedidoBebidas(modalidad="libre", preferencia=pref_bebidas))
    m.declare(PresupuestoCliente(disponible=presupuesto))
    return m


def escenario_a():
    m = _crear_motor_base()
    m.run()
    _imprimir_traza("Escenario a) fiesta_15 sin respuesta", m)
    reglas = _nombres_reglas(m)
    assert "R33_presentar_propuesta_final" in reglas, "Debe disparar R33"
    assert "R33c_registrar_rechazo" not in reglas, "No debe disparar R33c"
    assert "R33d_preguntar_etiqueta_no_gustada" not in reglas, "No debe disparar R33d"
    return m


def escenario_b():
    m = _crear_motor_base()
    m.run()
    m.declare(RespuestaCliente(acepta=True))
    m.declare(EstadoPago(estado="adelanto_realizado"))
    m.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=3))
    m.run()
    _imprimir_traza("Escenario b) aceptación con adelanto y congelamiento", m)
    reglas = _nombres_reglas(m)
    assert "R33b_registrar_aceptacion" in reglas, "Debe disparar R33b"
    assert "R40_congelamiento_precio" in reglas, "Debe disparar R40"
    assert "R41_confirmar_pago_y_fecha" in reglas, "Debe disparar R41"
    estados = [f for f in m.facts.values() if isinstance(f, EstadoProceso)]
    assert any(e.get("fecha_reservada") is True for e in estados), "Fecha debe quedar reservada"


def escenario_c():
    m = _crear_motor_base()
    m.run()
    m.declare(RespuestaCliente(acepta=True))
    m.declare(EstadoPago(estado="pendiente"))
    m.run()
    _imprimir_traza("Escenario c) aceptación con pago pendiente", m)
    reglas = _nombres_reglas(m)
    assert "R33b_registrar_aceptacion" in reglas, "Debe disparar R33b"
    assert "R41b_esperando_sena" in reglas, "Debe disparar R41b"
    assert "R41_confirmar_pago_y_fecha" not in reglas, "No debe disparar R41"
    estados = [f for f in m.facts.values() if isinstance(f, EstadoProceso)]
    assert any(e.get("fecha_reservada") is False for e in estados), "Fecha NO debe quedar reservada"


def escenario_d():
    # d1: evento a 10 días, rechaza + indica "entrada" + reemplaza -> R33c, R33d, R33e, R33f y R42
    fecha_10 = (date.today() + timedelta(days=10)).strftime("%Y-%m-%d")
    m1 = _crear_motor_base(fecha=fecha_10, dias_antes_evento=10)
    m1.run()

    m1.declare(RespuestaCliente(acepta=False))
    m1.run()
    _imprimir_traza("Escenario d1a) rechazo sin etiqueta (10 días)", m1)
    r_d1a = _nombres_reglas(m1)
    assert "R33c_registrar_rechazo" in r_d1a
    assert "R33d_preguntar_etiqueta_no_gustada" in r_d1a
    assert "R42_recargo_modificacion" not in r_d1a, "Rechazo sin reemplazo no debe disparar R42"
    assert not any(isinstance(f, ModificacionContratacion) for f in m1.facts.values())

    m1.declare(SolicitudCambioEtiqueta(etiqueta="entrada", opcion_elegida=""))
    m1.run()
    _imprimir_traza("Escenario d1b) indica etiqueta 'entrada' (10 días)", m1)
    r_d1b = _nombres_reglas(m1)
    assert "R33e_ofrecer_opciones_por_etiqueta" in r_d1b

    for f in list(m1.facts.values()):
        if isinstance(f, SolicitudCambioEtiqueta):
            m1.retract(f)
    m1.declare(SolicitudCambioEtiqueta(etiqueta="entrada", opcion_elegida="Papas fritas"))
    m1.run()
    _imprimir_traza("Escenario d1c) reemplaza 'entrada' (10 días)", m1)
    r_d1c = _nombres_reglas(m1)
    assert "R33f_aplicar_reemplazo_etiqueta" in r_d1c
    assert "R42_recargo_modificacion" in r_d1c, "A 10 días debe disparar R42 por encadenamiento"

    # d2: evento a 60 días, mismo reemplazo -> R33f sí, R42 no
    fecha_60 = (date.today() + timedelta(days=60)).strftime("%Y-%m-%d")
    m2 = _crear_motor_base(fecha=fecha_60, dias_antes_evento=60)
    m2.run()
    m2.declare(RespuestaCliente(acepta=False))
    m2.run()
    m2.declare(SolicitudCambioEtiqueta(etiqueta="entrada", opcion_elegida="Papas fritas"))
    m2.run()
    _imprimir_traza("Escenario d2) reemplaza 'entrada' (60 días)", m2)
    r_d2 = _nombres_reglas(m2)
    assert "R33f_aplicar_reemplazo_etiqueta" in r_d2
    assert "R42_recargo_modificacion" not in r_d2, "A 60 días NO debe disparar R42"


def escenario_e():
    m = _crear_motor_base(
        tipo="casamiento",
        plato_solicitado="empanadas",
        pref_bebidas="alcohol",
    )
    m.run()
    _imprimir_traza("Escenario e) casamiento + empanadas + alcohol", m)
    reglas = _nombres_reglas(m)
    assert "R19_plato_especifico" in reglas, "Debe disparar R19"
    assert "R35_alcohol_por_vaso" in reglas, "Debe disparar R35"
    assert "R36_vino_en_cena" in reglas, "Debe disparar R36"


def escenario_f():
    m = _crear_motor_base(
        tipo="casamiento",
        restricciones=("vegana",),
        presupuesto=5_000_000,
    )
    m.run()
    _imprimir_traza("Escenario f) restricción vegana", m)
    clases_comp = (
        RecepcionSeleccionada,
        EntradaSeleccionada,
        PlatoPrincipalSeleccionado,
        PostreSeleccionado,
        MesaDulceSeleccionada,
        PataFlambeadaSeleccionada,
    )
    for cls in clases_comp:
        for f in m.facts.values():
            if isinstance(f, cls):
                desc = _normalizar_texto(f.get("descripcion", "")).split("|")[0]
                if "version adaptada:" not in desc:
                    for kw in INCOMPATIBILIDADES_RESTRICCION["vegana"]:
                        assert kw not in desc, f"Componente '{desc}' contiene '{kw}' sin adaptar"
    val = [f.get("valido") for f in m.facts.values() if isinstance(f, EstadoValidacionAlimentaria)]
    assert val == [True], f"EstadoValidacionAlimentaria debe ser [True], fue {val}"


def escenario_g():
    m = _crear_motor_base(eventos_confirmados=2)
    m.run()
    _imprimir_traza("Escenario g) 2 eventos confirmados", m)
    reglas = _nombres_reglas(m)
    assert "R3_fecha_no_disponible" in reglas, "Debe disparar R3"
    assert not any(isinstance(f, PropuestaFinal) for f in m.facts.values()), "No debe generar PropuestaFinal"


def escenario_h():
    from PySide6.QtWidgets import QApplication, QMessageBox
    from App_menu import VentanaSistemaExperto

    avisos = []
    QMessageBox.warning = lambda parent, title, msg: avisos.append((title, msg))
    app = QApplication.instance() or QApplication([])
    v = VentanaSistemaExperto()

    mes_feb = v._inferir_mes_desde_fecha("10-2-2026")
    mes_jul_1 = v._inferir_mes_desde_fecha("15-07-2027")
    mes_jul_2 = v._inferir_mes_desde_fecha("2027-07-15")
    assert mes_feb == "febrero", f"Esperado febrero, obtenido {mes_feb}"
    assert mes_jul_1 == "julio", f"Esperado julio, obtenido {mes_jul_1}"
    assert mes_jul_2 == "julio", f"Esperado julio, obtenido {mes_jul_2}"

    m_feb = _crear_motor_base(fecha="2026-02-10", mes=mes_feb, dias_antes_evento=0)
    m_feb.run()
    _imprimir_traza("Escenario h1) 10-2-2026 -> febrero (R10)", m_feb)
    assert "R10_temporada_calida" in _nombres_reglas(m_feb)
    assert any(f.get("temporada") == "calida" for f in m_feb.facts.values() if isinstance(f, TemporadaClimatica))

    m_jul = _crear_motor_base(fecha="2027-07-15", mes=mes_jul_1)
    m_jul.run()
    _imprimir_traza("Escenario h2) 15-07-2027 -> julio (R11)", m_jul)
    assert "R11_temporada_fria" in _nombres_reglas(m_jul)
    assert any(f.get("temporada") == "fria" for f in m_jul.facts.values() if isinstance(f, TemporadaClimatica))

    # Fecha inválida: no ejecuta inferencia y avisa
    v._ultimo_motor = None
    v.txt_fecha.setText("31-99-2027")
    v.ejecutar_inferencia()
    assert v._ultimo_motor is None, "No debe ejecutar inferencia con fecha inválida"
    assert avisos and avisos[-1][0] == "Fecha inválida", f"Debe avisar fecha inválida: {avisos}"
    print("\n=== Escenario h3) Fecha inválida ===")
    print("  Aviso emitido:", avisos[-1])


if __name__ == "__main__":
    escenario_a()
    escenario_b()
    escenario_c()
    escenario_d()
    escenario_e()
    escenario_f()
    escenario_g()
    escenario_h()
    print("\nTODOS LOS ESCENARIOS (a)-(h) PASARON CORRECTAMENTE.")
