"""Prueba interactiva en dos etapas del motor experto de menú y catering.

Etapa 1: Deduce opciones desde menu_catering.csv, arma la propuesta y calcula costos.
Etapa 2: Pregunta al usuario si acepta la propuesta; solo si acepta dispara
las reglas de confirmación presupuestaria y contratación (R33b, R40, R41, R41b).
"""

import argparse
from typing import Callable

from Motor_menu import (
    AjustePresupuestario,
    BebidasSeleccionadas,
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


def _obtener(motor: MotorMenu, clase):
    return [h for h in motor.facts.values() if isinstance(h, clase)]


def preparar_motor_ejemplo(escenario: str = "casamiento") -> MotorMenu:
    """Inicializa el motor con datos de ejemplo sin declarar aún RespuestaCliente."""
    motor = MotorMenu()
    motor.reset()

    if escenario == "fiesta_15":
        motor.declare(Evento(tipo="fiesta_15", fecha="2027-01-15", mes="enero", invitados=90))
        motor.declare(DisponibilidadFecha(eventos_confirmados=0))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor.declare(ModalidadMenu(modalidad="unificado"))
        motor.declare(PreferenciasGastronomicas(preferencias="", plato_solicitado="", menu_especial=""))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Sin preferencias particulares"))
        motor.declare(PresupuestoCliente(disponible=2_500_000))
        motor.declare(CongelamientoPrecio(acordado=False, meses_anticipacion=0))
        motor.declare(EstadoPago(estado="pendiente"))
    else:
        motor.declare(Evento(tipo="casamiento", fecha="2027-01-20", mes="enero", invitados=120))
        motor.declare(DisponibilidadFecha(eventos_confirmados=0))
        motor.declare(SolicitudServicios(servicio_comida=True, servicio_bebidas=True, servicio_completo=True))
        motor.declare(ModalidadMenu(modalidad="diferenciado"))
        motor.declare(RestriccionAlimentaria(tipo="celiaquia"))
        motor.declare(PreferenciasGastronomicas(preferencias="platos frios", plato_solicitado="Napolitana", menu_especial=""))
        motor.declare(PedidoBebidas(modalidad="libre", preferencia="Con alcohol y vino"))
        motor.declare(PresupuestoCliente(disponible=3_000_000))
        motor.declare(CongelamientoPrecio(acordado=True, meses_anticipacion=2))
        motor.declare(EstadoPago(estado="adelanto_realizado"))

    return motor


def mostrar_propuesta_etapa1(motor: MotorMenu) -> None:
    """Imprime en pantalla la propuesta armada y los montos estimados."""
    print("\n" + "=" * 68)
    print("ETAPA 1 — PROPUESTA DE MENÚ Y PRESUPUESTO ESTIMADO")
    print("=" * 68)

    ev = _obtener(motor, Evento)
    if ev:
        e = ev[0]
        print(f"Evento: {e.get('tipo')} | Fecha: {e.get('fecha')} ({e.get('mes')}) | Invitados: {e.get('invitados')}")

    prop_cat = _obtener(motor, PropuestaCateringSeleccionada)
    if prop_cat:
        print(f"Propuesta deducida: {prop_cat[0].get('propuesta')} ({prop_cat[0].get('motivo')})")

    print("\nComponentes seleccionados:")
    for etiqueta, clase in (
        ("Recepción", RecepcionSeleccionada),
        ("Entrada", EntradaSeleccionada),
        ("Plato Principal", PlatoPrincipalSeleccionado),
        ("Postre", PostreSeleccionado),
        ("Mesa Dulce", MesaDulceSeleccionada),
        ("Pata Flambeada", PataFlambeadaSeleccionada),
    ):
        hechos = _obtener(motor, clase)
        if hechos:
            print(f"  - {etiqueta}: {hechos[0].get('descripcion')} (${hechos[0].get('costo'):,.0f})")
        else:
            print(f"  - {etiqueta}: [Retirado por ajuste]")

    bebs = _obtener(motor, BebidasSeleccionadas)
    if bebs:
        print("\nBebidas:")
        for b in bebs:
            print(f"  - {b.get('detalle')}")

    opcs = _obtener(motor, OpcionesMenuDeducidas)
    if opcs:
        print("\nOpciones disponibles según menu_catering.csv:")
        for o in opcs:
            print(f"  - {o.get('categoria')}: {o.get('opciones')}")

    ajustes = _obtener(motor, AjustePresupuestario)
    if ajustes:
        print("\nAjustes presupuestarios aplicados:")
        for aj in ajustes:
            print(f"  - {aj.get('modificaciones')}")

    c_comida = _obtener(motor, CostoTotalComida)
    c_bebidas = _obtener(motor, CostoBebidas)
    p_est = _obtener(motor, PresupuestoTotalEstimado)
    p_cli = _obtener(motor, PresupuestoCliente)
    prop_final = _obtener(motor, PropuestaFinal)

    print("\nResumen económico:")
    if p_cli:
        print(f"  - Presupuesto disponible del cliente: ${p_cli[0].get('disponible'):,.0f}")
    if c_comida:
        print(f"  - Costo total comida: ${c_comida[0].get('importe'):,.0f}")
    if c_bebidas:
        print(f"  - Costo bebidas: ${c_bebidas[0].get('importe'):,.0f}")
    if p_est:
        print(f"  - Presupuesto total estimado: ${p_est[0].get('importe'):,.0f}")
    if prop_final:
        pf = prop_final[0]
        print(f"  - Estado propuesta: presentada={pf.get('presentada')} | aceptada={pf.get('aceptada')}")


def preguntar_aceptacion(input_fn: Callable[[str], str] = input) -> bool:
    """Solicita al usuario si acepta la propuesta armada."""
    while True:
        resp = input_fn("\n¿Te gusta y aceptás esta propuesta? (s/n): ").strip().lower()
        if resp in ("s", "si", "sí"):
            return True
        if resp in ("n", "no"):
            return False
        print("Respuesta inválida. Ingresá 's' (sí) o 'n' (no).")


def ejecutar_prueba_interactiva(
    escenario: str = "casamiento",
    input_fn: Callable[[str], str] = input,
) -> MotorMenu:
    """Ejecuta el flujo completo en dos etapas e imprime el resultado final."""
    motor = preparar_motor_ejemplo(escenario=escenario)
    motor.run()
    while True:
        mostrar_propuesta_etapa1(motor)

        val_pres = _obtener(motor, EstadoValidacionPresupuestaria)
        prop_final = _obtener(motor, PropuestaFinal)
        if not prop_final or not (val_pres and val_pres[0].get("valido") is True):
            print("\nNo hay una propuesta válida para confirmar (revisar disponibilidad o presupuesto).")
            return motor

        acepta = preguntar_aceptacion(input_fn=input_fn)

        if acepta:
            print("\n" + "=" * 68)
            print("ETAPA 2 — CONFIRMACIÓN DE PRESUPUESTO Y CONTRATACIÓN")
            print("=" * 68)
            motor.declare(RespuestaCliente(acepta=True))
            motor.run()

            pf = _obtener(motor, PropuestaFinal)[0]
            estados = _obtener(motor, EstadoProceso)
            acciones = [e.get("accion_contratacion") for e in estados if "accion_contratacion" in e]
            reservas = [e.get("fecha_reservada") for e in estados if "fecha_reservada" in e]

            print("Propuesta ACEPTADA por el cliente.")
            print(f"PropuestaFinal -> aceptada={pf.get('aceptada')} | total=${pf.get('presupuesto_total'):,.0f}")
            if reservas:
                print(f"Fecha reservada: {'Sí' if reservas[-1] else 'No'}")
            for acc in acciones:
                print(f"  - Acción de contratación: {acc}")
            break

        # El cliente dijo que NO -> el motor pregunta qué etiqueta no le gusta y deduce opciones
        motor.declare(RespuestaCliente(acepta=False))
        motor.run()

        print("\n" + "=" * 68)
        print("ETAPA 2 — PROPUESTA RECHAZADA: AJUSTE POR ETIQUETA")
        print("=" * 68)

        preg = _obtener(motor, OpcionesReemplazoEtiqueta)
        if preg:
            print(f"{preg[0].get('pregunta')}")
            print(f"Etiquetas disponibles: {preg[0].get('opciones')}")
            print(f"Restricciones cargadas: {preg[0].get('restricciones')}")

        etiqueta = input_fn("Ingresá la etiqueta que querés cambiar (o Enter para salir sin confirmar): ").strip()
        if not etiqueta:
            pf = _obtener(motor, PropuestaFinal)[0]
            print("Propuesta RECHAZADA por el cliente. No se confirmó presupuesto ni se reservó fecha.")
            print(f"PropuestaFinal -> aceptada={pf.get('aceptada')}")
            break

        motor.declare(SolicitudCambioEtiqueta(etiqueta=etiqueta, opcion_elegida=""))
        motor.run()

        opcs_reemp = [o for o in _obtener(motor, OpcionesReemplazoEtiqueta) if o.get("etiqueta") != "pendiente"]
        if not opcs_reemp or opcs_reemp[-1].get("etiqueta") == "invalida":
            msg = opcs_reemp[-1].get("nota_adaptacion") if opcs_reemp else "Etiqueta inválida."
            print(f"Aviso del motor: {msg}")
            # Limpiar solicitud inválida para volver a preguntar
            for s in _obtener(motor, SolicitudCambioEtiqueta):
                motor.retract(s)
            for o in _obtener(motor, OpcionesReemplazoEtiqueta):
                if o.get("etiqueta") == "invalida":
                    motor.retract(o)
            continue

        detalle_reemp = opcs_reemp[-1]
        lista_opciones = [x.strip() for x in detalle_reemp.get("opciones", "").split(",") if x.strip()]
        es_seleccion_multiple = detalle_reemp.get("seleccion_multiple") is True

        print(f"\n{detalle_reemp.get('pregunta')}")
        print(f"Nota ({detalle_reemp.get('restricciones')}): {detalle_reemp.get('nota_adaptacion')}")
        for idx, opc in enumerate(lista_opciones, start=1):
            print(f"  {idx}. {opc}")

        if es_seleccion_multiple:
            # Selección múltiple: el usuario puede ingresar varios números o nombres separados por coma
            print("(Podés ingresar uno o varios números separados por coma, ej: 1,3  o  Vino, Agua mineral)")
            sel = input_fn("Seleccioná las bebidas (Enter para cancelar): ").strip()
            if not sel:
                print("Sin cambios aplicados. No se confirmó presupuesto ni se reservó fecha.")
                break

            partes = [p.strip() for p in sel.split(",") if p.strip()]
            elegidas = []
            for parte in partes:
                if parte.isdigit() and 1 <= int(parte) <= len(lista_opciones):
                    elegidas.append(lista_opciones[int(parte) - 1])
                else:
                    elegidas.append(parte)

            opcion_elegida = ", ".join(elegidas)
            print(f"\nBebidas seleccionadas: {opcion_elegida}")
        else:
            sel = input_fn("Elegí el número o nombre de la nueva opción (Enter para cancelar): ").strip()
            if not sel:
                print("Sin cambios aplicados. No se confirmó presupuesto ni se reservó fecha.")
                break

            if sel.isdigit() and 1 <= int(sel) <= len(lista_opciones):
                opcion_elegida = lista_opciones[int(sel) - 1]
            else:
                opcion_elegida = sel

        motor.declare(SolicitudCambioEtiqueta(etiqueta=etiqueta, opcion_elegida=opcion_elegida))
        motor.run()

        # Mostrar el estado actualizado de las bebidas guardadas en el motor
        if es_seleccion_multiple:
            bebs_act = _obtener(motor, BebidasSeleccionadas)
            if bebs_act:
                print("\nBebidas guardadas en el motor:")
                for b in bebs_act:
                    print(f"  - {b.get('detalle')}")
        else:
            print(f"\nOpción actualizada para '{detalle_reemp.get('etiqueta')}': {opcion_elegida}")

    return motor


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Prueba interactiva en dos etapas del MotorMenu.")
    parser.add_argument(
        "--escenario",
        choices=("casamiento", "fiesta_15"),
        default="casamiento",
        help="Escenario de ejemplo a evaluar (por defecto: casamiento).",
    )
    args = parser.parse_args()
    ejecutar_prueba_interactiva(escenario=args.escenario)
