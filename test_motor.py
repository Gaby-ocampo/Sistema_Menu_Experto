import tempfile
import unittest
from pathlib import Path

from Motor_menu import (
    AjustePresupuestario,
    BEBIDAS_ALCOHOLICAS,
    BebidasSeleccionadas,
    CatalogoMenuItem,
    CongelamientoPrecio,
    CostoBebidas,
    CostoTotalComida,
    DisponibilidadFecha,
    EntradaSeleccionada,
    EstadoPago,
    EstadoProceso,
    EstadoValidacionPresupuestaria,
    Evento,
    MesaDulceSeleccionada,
    ModalidadMenu,
    MotorMenu,
    OpcionesMenuDeducidas,
    OpcionesReemplazoEtiqueta,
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
    SolicitudCambioEtiqueta,
    SolicitudServicios,
)


def _obtener_hechos(motor: MotorMenu, clase):
    return [h for h in motor.facts.values() if isinstance(h, clase)]


class TestMotorMenu(unittest.TestCase):
    def test_1_caso_base_presupuesto_suficiente(self):
        """Caso base: carga menu_catering.csv, deduce cena_almuerzo, calcula costos y genera PropuestaFinal."""
        motor = MotorMenu()
        motor.reset()

        catalogo = _obtener_hechos(motor, CatalogoMenuItem)
        self.assertEqual(len(catalogo), 60)

        motor.declare(Evento(tipo="casamiento", fecha="2027-01-20", mes="enero", invitados=100))
        motor.declare(DisponibilidadFecha(eventos_confirmados=0))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor.declare(ModalidadMenu(modalidad="unificado"))
        motor.declare(PreferenciasGastronomicas(preferencias="platos frios", plato_solicitado="Napolitana", menu_especial=""))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Con alcohol y vino"))
        motor.declare(PresupuestoCliente(disponible=3_000_000))
        motor.declare(RespuestaCliente(acepta=True))
        motor.declare(EstadoPago(estado="adelanto_realizado"))
        motor.run()

        prop_catering = _obtener_hechos(motor, PropuestaCateringSeleccionada)
        self.assertEqual(len(prop_catering), 1)
        self.assertEqual(prop_catering[0].get("propuesta"), "cena_almuerzo")

        self.assertEqual(len(_obtener_hechos(motor, RecepcionSeleccionada)), 1)
        self.assertEqual(len(_obtener_hechos(motor, EntradaSeleccionada)), 1)
        plato = _obtener_hechos(motor, PlatoPrincipalSeleccionado)
        self.assertEqual(len(plato), 1)
        self.assertIn("Napolitana", plato[0].get("descripcion"))
        self.assertEqual(len(_obtener_hechos(motor, PostreSeleccionado)), 1)
        self.assertEqual(len(_obtener_hechos(motor, MesaDulceSeleccionada)), 1)
        self.assertEqual(len(_obtener_hechos(motor, PataFlambeadaSeleccionada)), 1)

        c_comida = _obtener_hechos(motor, CostoTotalComida)[0].get("importe")
        c_bebidas = _obtener_hechos(motor, CostoBebidas)[0].get("importe")
        p_est = _obtener_hechos(motor, PresupuestoTotalEstimado)[0].get("importe")
        self.assertEqual(c_comida, 1_350_000)
        self.assertEqual(c_bebidas, 250_000)
        self.assertEqual(p_est, 1_600_000)

        prop_final = _obtener_hechos(motor, PropuestaFinal)
        self.assertEqual(len(prop_final), 1)
        self.assertEqual(prop_final[0].get("presupuesto_total"), 1_600_000)
        self.assertTrue(prop_final[0].get("aceptada"))

    def test_2_ajuste_presupuestario_y_recortes(self):
        """Caso con presupuesto ajustado: dispara R29-R31 y genera PropuestaFinal dentro del presupuesto."""
        motor = MotorMenu()
        motor.reset()

        # 200 invitados -> total inicial: 200 * (2000+2500+4500+1500+1500+1500) + 200*2500 = 3.200.000
        # Presupuesto disponible = 2.400.000 -> debe retirar recepcion (-400.000) y entrada (-500.000) -> 2.300.000
        motor.declare(Evento(tipo="cumple_adulto", fecha="2027-07-15", mes="julio", invitados=200))
        motor.declare(DisponibilidadFecha(eventos_confirmados=1))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=False))
        motor.declare(ModalidadMenu(modalidad="unificado"))
        motor.declare(PreferenciasGastronomicas(preferencias="Comida tradicional", plato_solicitado="", menu_especial=""))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Sin preferencias particulares"))
        motor.declare(PresupuestoCliente(disponible=2_400_000))
        motor.declare(RespuestaCliente(acepta=True))
        motor.declare(EstadoPago(estado="pendiente"))
        motor.run()

        ajustes = _obtener_hechos(motor, AjustePresupuestario)
        self.assertGreaterEqual(len(ajustes), 3)
        self.assertEqual(len(_obtener_hechos(motor, RecepcionSeleccionada)), 0)
        self.assertEqual(len(_obtener_hechos(motor, EntradaSeleccionada)), 0)
        self.assertEqual(len(_obtener_hechos(motor, MesaDulceSeleccionada)), 1)

        prop_final = _obtener_hechos(motor, PropuestaFinal)
        self.assertEqual(len(prop_final), 1)
        self.assertEqual(prop_final[0].get("presupuesto_total"), 2_300_000)
        self.assertLessEqual(prop_final[0].get("presupuesto_total"), 2_400_000)

    def test_3_evento_sin_alcohol_y_fecha_no_disponible(self):
        """Verifica exclusion de alcohol en fiesta_15 y detencion cuando hay 2 eventos confirmados."""
        # 3a: fiesta_15 -> propuesta lunch, sin bebidas alcoholicas
        motor = MotorMenu()
        motor.reset()
        motor.declare(Evento(tipo="fiesta_15", fecha="2027-01-15", mes="enero", invitados=80))
        motor.declare(DisponibilidadFecha(eventos_confirmados=0))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor.declare(ModalidadMenu(modalidad="unificado"))
        motor.declare(RestriccionAlimentaria(tipo="vegetariana"))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Quiero alcohol"))
        motor.declare(PresupuestoCliente(disponible=3_000_000))
        motor.declare(RespuestaCliente(acepta=False))
        motor.declare(EstadoPago(estado="pendiente"))
        motor.run()

        prop_catering = _obtener_hechos(motor, PropuestaCateringSeleccionada)
        self.assertEqual(prop_catering[0].get("propuesta"), "lunch")

        opcs_beb = [o for o in _obtener_hechos(motor, OpcionesMenuDeducidas) if o.get("categoria") == "bebida"]
        self.assertEqual(len(opcs_beb), 1)
        opciones_lista = [x.strip().lower() for x in opcs_beb[0].get("opciones").split(",")]
        for alc in BEBIDAS_ALCOHOLICAS:
            self.assertNotIn(alc, opciones_lista)

        detalles_beb = [b.get("detalle") for b in _obtener_hechos(motor, BebidasSeleccionadas)]
        self.assertIn("excluir todas las bebidas alcoholicas de la propuesta", detalles_beb)

        # 3b: eventos_confirmados = 2 -> R3 detiene el motor sin generar propuesta
        motor_bloqueado = MotorMenu()
        motor_bloqueado.reset()
        motor_bloqueado.declare(Evento(tipo="fiesta_15", fecha="2027-01-15", mes="enero", invitados=80))
        motor_bloqueado.declare(DisponibilidadFecha(eventos_confirmados=2))
        motor_bloqueado.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor_bloqueado.declare(PresupuestoCliente(disponible=3_000_000))
        motor_bloqueado.run()

        estados = _obtener_hechos(motor_bloqueado, EstadoProceso)
        self.assertTrue(any(e.get("continuar_presupuesto") is False for e in estados))
        self.assertEqual(len(_obtener_hechos(motor_bloqueado, PropuestaFinal)), 0)

    def test_4_precios_desde_csv_con_fallback(self):
        """Verifica que precio por plato del CSV se use cuando > 0 y haga fallback cuando esta vacio."""
        contenido_csv = "\n".join([
            "propuesta,categoria,nombre,precio por plato,activo",
            "cena_almuerzo,recepcion,Recepcion especial,3000,TRUE",
            "cena_almuerzo,entrada,Vittel Tone,3500,TRUE",
            "cena_almuerzo,plato_principal,Pollo dorado con papas doradas,5000,TRUE",
            "cena_almuerzo,postre,Helado,,TRUE",
            "cena_almuerzo,mitad_de_fiesta,Mesa dulce,2000,TRUE",
            "cena_almuerzo,mitad_de_fiesta,Pata flambeada,2500,TRUE",
            "cena_almuerzo,bebida,Agua mineral,1000,TRUE",
        ])
        with tempfile.TemporaryDirectory() as tmpdir:
            ruta_tmp = Path(tmpdir) / "menu_test.csv"
            ruta_tmp.write_text(contenido_csv, encoding="utf-8")

            motor = MotorMenu(ruta_csv=ruta_tmp)
            motor.reset()
            motor.declare(Evento(tipo="casamiento", fecha="2027-02-10", mes="febrero", invitados=10))
            motor.declare(DisponibilidadFecha(eventos_confirmados=0))
            motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=False))
            motor.declare(ModalidadMenu(modalidad="unificado"))
            motor.declare(PedidoBebidas(modalidad="libre", preferencia="Sin preferencias particulares"))
            motor.declare(PresupuestoCliente(disponible=500_000))
            motor.declare(RespuestaCliente(acepta=True))
            motor.declare(EstadoPago(estado="pago_confirmado"))
            motor.run()

            # Comida: 10 * (3000 + 3500 + 5000 + 1500[fallback] + 2000 + 2500) = 175.000
            # Bebidas: 10 * 1000 = 10.000
            c_comida = _obtener_hechos(motor, CostoTotalComida)[0].get("importe")
            c_bebidas = _obtener_hechos(motor, CostoBebidas)[0].get("importe")
            self.assertEqual(c_comida, 175_000.0)
            self.assertEqual(c_bebidas, 10_000.0)

            prop_final = _obtener_hechos(motor, PropuestaFinal)[0]
            self.assertEqual(prop_final.get("presupuesto_total"), 185_000.0)

    def test_5_dos_etapas_aceptacion_y_rechazo(self):
        """Verifica separacion en dos etapas: sin aceptacion no corren R40/R41/R41b."""
        def iniciar_etapa_1():
            m = MotorMenu()
            m.reset()
            m.declare(Evento(tipo="casamiento", fecha="2027-01-20", mes="enero", invitados=100))
            m.declare(DisponibilidadFecha(eventos_confirmados=0))
            m.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
            m.declare(ModalidadMenu(modalidad="unificado"))
            m.declare(PedidoBebidas(modalidad="libre", preferencia="Con alcohol y vino"))
            m.declare(PresupuestoCliente(disponible=3_000_000))
            m.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=2))
            m.declare(EstadoPago(estado="adelanto_realizado"))
            m.run()
            return m

        # Etapa 1 sin RespuestaCliente: propuesta presentada, sin contratacion aun
        m_si = iniciar_etapa_1()
        pf_etapa1 = _obtener_hechos(m_si, PropuestaFinal)
        self.assertEqual(len(pf_etapa1), 1)
        self.assertTrue(pf_etapa1[0].get("presentada"))
        self.assertFalse(pf_etapa1[0].get("aceptada"))
        estados_etapa1 = _obtener_hechos(m_si, EstadoProceso)
        self.assertFalse(any("accion_contratacion" in e or "fecha_reservada" in e for e in estados_etapa1))

        # Etapa 2a: acepta -> corren R33b, R40 y R41
        m_si.declare(RespuestaCliente(acepta=True))
        m_si.run()
        pf_si = _obtener_hechos(m_si, PropuestaFinal)[0]
        self.assertTrue(pf_si.get("aceptada"))
        estados_si = _obtener_hechos(m_si, EstadoProceso)
        self.assertTrue(any(e.get("fecha_reservada") is True for e in estados_si))
        self.assertTrue(any("congelamiento de precio" in e.get("accion_contratacion", "") for e in estados_si))

        # Etapa 2b: rechaza -> R33c registra rechazo y NO corren R40/R41/R41b
        m_no = iniciar_etapa_1()
        m_no.declare(RespuestaCliente(acepta=False))
        m_no.run()
        pf_no = _obtener_hechos(m_no, PropuestaFinal)[0]
        self.assertFalse(pf_no.get("aceptada"))
        estados_no = _obtener_hechos(m_no, EstadoProceso)
        self.assertTrue(any(e.get("propuesta_rechazada") is True for e in estados_no))
        self.assertFalse(any(e.get("fecha_reservada") is True for e in estados_no))
        self.assertFalse(any("congelamiento de precio" in e.get("accion_contratacion", "") for e in estados_no))

    def test_6_rechazo_pregunta_etiqueta_y_opciones_por_restriccion(self):
        """Si el cliente dice NO, pregunta etiqueta, filtra por restricciones y aplica reemplazo."""
        motor = MotorMenu()
        motor.reset()
        motor.declare(Evento(tipo="casamiento", fecha="2027-01-20", mes="enero", invitados=100))
        motor.declare(DisponibilidadFecha(eventos_confirmados=0))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor.declare(ModalidadMenu(modalidad="unificado"))
        motor.declare(RestriccionAlimentaria(tipo="celiaquia"))
        motor.declare(RestriccionAlimentaria(tipo="lactosa"))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Con alcohol y vino"))
        motor.declare(PresupuestoCliente(disponible=3_000_000))
        motor.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=2))
        motor.declare(EstadoPago(estado="adelanto_realizado"))
        motor.run()

        # Cliente dice NO -> R33c + R33d preguntan que etiqueta no le gusto
        motor.declare(RespuestaCliente(acepta=False))
        motor.run()
        preg = _obtener_hechos(motor, OpcionesReemplazoEtiqueta)
        self.assertEqual(len(preg), 1)
        self.assertEqual(preg[0].get("etiqueta"), "pendiente")
        self.assertIn("plato_principal", preg[0].get("opciones"))

        # Cliente indica "plato_principal" -> R33e ofrece opciones compatibles con celiaquia + lactosa
        motor.declare(SolicitudCambioEtiqueta(etiqueta="plato_principal", opcion_elegida=""))
        motor.run()
        opcs = [o for o in _obtener_hechos(motor, OpcionesReemplazoEtiqueta) if o.get("etiqueta") == "plato_principal"]
        self.assertEqual(len(opcs), 1)
        texto_opcs = opcs[0].get("opciones")
        self.assertIn("Pollo dorado con papas doradas", texto_opcs)
        self.assertNotIn("Napolitana", texto_opcs)  # excluida por celiaquia + lactosa

        # Cliente elige "Pollo dorado con papas doradas" -> R33f actualiza y luego acepta
        motor.declare(SolicitudCambioEtiqueta(etiqueta="plato_principal", opcion_elegida="Pollo dorado con papas doradas"))
        motor.run()
        plato = _obtener_hechos(motor, PlatoPrincipalSeleccionado)[0]
        self.assertIn("Pollo dorado con papas doradas", plato.get("descripcion"))

        motor.declare(RespuestaCliente(acepta=True))
        motor.run()
        pf = _obtener_hechos(motor, PropuestaFinal)[0]
        self.assertTrue(pf.get("aceptada"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
