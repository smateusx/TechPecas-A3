from datetime import date
from decimal import Decimal

import mysql.connector
import streamlit as st

from utils.banco import STATUS_PEDIDO, cancelar_pedido, consultar, guardar_aviso, mostrar_aviso
from utils.mensagens import explicar_erro_banco

st.caption("Escolha status e período. O dia final entra na lista. Cancelar pede confirmação e não apaga o registro.")
mostrar_aviso()

status = st.pills(
    "Status",
    STATUS_PEDIDO,
    default=list(STATUS_PEDIDO),
    selection_mode="multi",
    width="stretch",
    help="Marque só o que você quer ver. Sem nenhum status, a lista fica vazia.",
    key="filtro_status",
)
with st.container(horizontal=True, vertical_alignment="bottom"):
    inicio = st.date_input(
        "De",
        value=date(2026, 1, 1),
        help="Primeiro dia do período.",
        key="filtro_inicio",
    )
    fim = st.date_input(
        "Até",
        value=date(2026, 12, 31),
        help="Último dia do período, inclusive.",
        key="filtro_fim",
    )
    nome = st.text_input(
        "Cliente",
        placeholder="Parte do nome",
        help="Deixe em branco para ver todos os clientes do período.",
        key="filtro_nome",
    )

if not status:
    st.warning(
        "Marque ao menos um status. Os botões acima são o filtro.",
        title="Nenhum status",
        icon=":material/filter_list:",
    )
    st.stop()

if inicio > fim:
    st.warning(
        "A data inicial está depois da data final. Troque De e Até.",
        title="Período inválido",
        icon=":material/event:",
    )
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
    st.error(explicar_erro_banco(erro), title="Não foi possível consultar", icon=":material/error:")
    st.stop()

if nome.strip():
    termo = nome.strip().casefold()
    pedidos = [p for p in pedidos if termo in p["nome_Cliente"].casefold()]

if not pedidos:
    st.info(
        "Nada encontrado. Amplie o período, marque mais status ou apague o nome.",
        title="Sem resultados",
        icon=":material/search_off:",
    )
    st.stop()

soma = sum((Decimal(str(p["valor_Pedido"])) for p in pedidos), Decimal("0"))
with st.container(horizontal=True):
    st.metric("Pedidos nesta lista", len(pedidos))
    st.metric("Soma dos totais", "R$ %.2f" % soma)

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

cancelaveis = [p for p in pedidos if p["status_Pedido"] not in ("Cancelado", "Entregue")]
if not cancelaveis:
    st.caption("Pedido entregue ou já cancelado não entra no cancelamento.")
    st.stop()

opcoes = {
    "%s — %s — %s" % (p["id_Pedido"], p["nome_Cliente"], p["status_Pedido"]): p
    for p in cancelaveis
}


@st.dialog("Cancelar pedido", icon=":material/cancel:")
def confirmar_cancelamento(pedido):
    st.write(
        "O pedido %s de %s passa para Cancelado. O registro continua no banco "
        "e a reserva de estoque volta."
        % (pedido["id_Pedido"], pedido["nome_Cliente"])
    )
    with st.container(horizontal=True):
        voltar = st.button("Voltar", icon=":material/arrow_back:")
        confirmar = st.button("Confirmar cancelamento", icon=":material/check:", type="primary")
    if voltar:
        st.rerun()
    if not confirmar:
        return
    try:
        cancelar_pedido(pedido["id_Pedido"])
    except ValueError as erro:
        st.error(str(erro), title="Não cancelou", icon=":material/error:")
    except mysql.connector.Error as erro:
        st.error(explicar_erro_banco(erro), title="O banco recusou o cancelamento", icon=":material/error:")
    else:
        guardar_aviso(
            "Pedido cancelado",
            "O pedido %s foi cancelado e a reserva de estoque voltou." % pedido["id_Pedido"],
        )
        st.rerun()


escolhido = st.selectbox(
    "Pedido para cancelar",
    list(opcoes.keys()),
    help="Só aparecem pedidos que ainda podem ser cancelados.",
    key="pedido_cancelar",
)
if st.button("Cancelar pedido", icon=":material/cancel:"):
    confirmar_cancelamento(opcoes[escolhido])
