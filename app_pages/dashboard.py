from decimal import Decimal

import mysql.connector
import streamlit as st

from utils.banco import consultar
from utils.mensagens import explicar_erro_banco

st.caption("Resumo da loja. Pedido cancelado não entra no faturamento.")

try:
    totais = consultar(
        """
        SELECT
            (SELECT COUNT(*) FROM Cliente) AS clientes,
            (SELECT COUNT(*) FROM Pedido WHERE status_Pedido <> 'Cancelado') AS pedidos,
            (SELECT COALESCE(SUM(valor_Pedido), 0) FROM Pedido
             WHERE status_Pedido <> 'Cancelado') AS faturamento
        """
    )[0]
    por_status = consultar(
        """
        SELECT status_Pedido AS status, COUNT(*) AS pedidos
        FROM Pedido
        GROUP BY status_Pedido
        ORDER BY pedidos DESC, status_Pedido
        """
    )
    recentes = consultar(
        """
        SELECT p.id_Pedido, p.data_Pedido, c.nome_Cliente, p.status_Pedido, p.valor_Pedido
        FROM Pedido p
        INNER JOIN Cliente c ON c.id_Cliente = p.pedido_id_Cliente
        ORDER BY p.data_Pedido DESC
        LIMIT 5
        """
    )
    reposicao = consultar(
        """
        SELECT pr.nome_Produto,
               e.quantidade_disponivel_Estoque - e.quantidade_reservada_Estoque AS livre,
               e.Estoque_minimo
        FROM Estoque e
        INNER JOIN Produto pr ON pr.id_Produto = e.estoque_id_Produto
        WHERE e.quantidade_disponivel_Estoque - e.quantidade_reservada_Estoque < e.Estoque_minimo
        ORDER BY pr.nome_Produto
        """
    )
except mysql.connector.Error as erro:
    st.error(explicar_erro_banco(erro), title="Não foi possível montar o painel", icon=":material/error:")
    st.stop()

with st.container(horizontal=True):
    st.metric("Clientes", int(totais["clientes"]), border=True)
    st.metric("Pedidos em aberto ou concluídos", int(totais["pedidos"]), border=True)
    st.metric("Faturamento", "R$ %.2f" % Decimal(str(totais["faturamento"])), border=True)
    st.metric("Abaixo do mínimo", len(reposicao), border=True)

st.subheader("Pedidos por status", icon=":material/bar_chart:")
if por_status:
    st.bar_chart(
        por_status,
        x="status",
        y="pedidos",
        x_label="Status",
        y_label="Pedidos",
        height=260,
        alt="Quantidade de pedidos em cada status",
    )
else:
    st.caption("Ainda não há pedidos.")

st.subheader("Últimos pedidos", icon=":material/receipt_long:")
st.dataframe(
    recentes,
    hide_index=True,
    alt="Cinco pedidos mais recentes, com cliente, status e total",
    column_config={
        "id_Pedido": st.column_config.NumberColumn("Pedido", format="%d"),
        "data_Pedido": st.column_config.DatetimeColumn("Data", format="DD/MM/YYYY"),
        "nome_Cliente": st.column_config.TextColumn("Cliente"),
        "status_Pedido": st.column_config.TextColumn("Status"),
        "valor_Pedido": st.column_config.NumberColumn("Total", format="R$ %.2f"),
    },
)

st.subheader("Reposição", icon=":material/inventory_2:")
if reposicao:
    st.dataframe(
        reposicao,
        hide_index=True,
        alt="Produtos cujo saldo livre está abaixo do mínimo",
        column_config={
            "nome_Produto": st.column_config.TextColumn("Produto"),
            "livre": st.column_config.NumberColumn("Livre", format="%d"),
            "Estoque_minimo": st.column_config.NumberColumn("Mínimo", format="%d"),
        },
    )
else:
    st.caption("Nenhum produto está abaixo do mínimo.")
