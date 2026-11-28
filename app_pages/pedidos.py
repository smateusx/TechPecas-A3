from datetime import date

import mysql.connector
import streamlit as st

from utils.banco import STATUS_PEDIDO, cancelar_pedido, consultar, guardar_aviso, mostrar_aviso

st.caption("Filtre por status e data. Cancelar não apaga o pedido.")
mostrar_aviso()

status = st.pills(
    "Status",
    STATUS_PEDIDO,
    default=list(STATUS_PEDIDO),
    selection_mode="multi",
    width="stretch",
    key="filtro_status",
)
with st.container(horizontal=True, vertical_alignment="bottom"):
    inicio = st.date_input("De", value=date(2026, 1, 1), key="filtro_inicio")
    fim = st.date_input("Até", value=date(2026, 12, 31), key="filtro_fim")

if not status:
    st.info("Marque ao menos um status para listar os pedidos.", title="Nenhum status")
    st.stop()

marcas = ", ".join(["%s"] * len(status))
try:
    pedidos = consultar(
        """
        SELECT p.id_Pedido, p.data_Pedido, c.nome_Cliente, p.status_Pedido,
               p.valor_Pedido, p.valor_do_frete_Pedido
        FROM Pedido p
        INNER JOIN Cliente c ON c.id_Cliente = p.pedido_id_Cliente
        WHERE p.status_Pedido IN (%s)
          AND p.data_Pedido >= %%s
          AND p.data_Pedido < DATE_ADD(%%s, INTERVAL 1 DAY)
        ORDER BY p.data_Pedido DESC
        """ % marcas,
        tuple(status) + (inicio, fim),
    )
except mysql.connector.Error as erro:
    st.error(erro.msg, title="Não foi possível consultar")
    st.stop()

if not pedidos:
    st.info("Nenhum pedido nesse filtro.", title="Sem resultados")
    st.stop()

st.dataframe(
    pedidos,
    hide_index=True,
    alt="Pedidos do período filtrado, com cliente, status e valores",
    column_config={
        "id_Pedido": st.column_config.NumberColumn("Pedido", format="%d"),
        "data_Pedido": st.column_config.DatetimeColumn("Data", format="DD/MM/YYYY"),
        "nome_Cliente": st.column_config.TextColumn("Cliente"),
        "status_Pedido": st.column_config.TextColumn("Status"),
        "valor_Pedido": st.column_config.NumberColumn("Total", format="R$ %.2f"),
        "valor_do_frete_Pedido": st.column_config.NumberColumn("Frete", format="R$ %.2f"),
    },
)

opcoes = {
    "%s — %s — %s" % (p["id_Pedido"], p["nome_Cliente"], p["status_Pedido"]): p["id_Pedido"]
    for p in pedidos
}
escolhido = st.selectbox("Pedido para cancelar", list(opcoes.keys()), key="pedido_cancelar")
if st.button("Cancelar pedido", icon=":material/cancel:"):
    try:
        cancelar_pedido(opcoes[escolhido])
        guardar_aviso(
            "Pedido cancelado",
            "A reserva de estoque foi desfeita. O registro continua no banco.",
        )
        st.rerun()
    except ValueError as erro:
        st.error(str(erro), title="Não cancelou")
    except mysql.connector.Error as erro:
        st.error(erro.msg, title="O banco recusou o cancelamento")
