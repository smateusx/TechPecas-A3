import mysql.connector
import streamlit as st

from utils.banco import consultar

st.caption("Saldo livre é a quantidade disponível menos a reservada.")

try:
    linhas = consultar(
        """
        SELECT pr.nome_Produto, m.nome_Marca, c.nome_Categoria, pr.preco_Produto,
               e.quantidade_disponivel_Estoque, e.quantidade_reservada_Estoque,
               e.Estoque_minimo
        FROM Produto pr
        INNER JOIN Marca m ON m.id_Marca = pr.produto_id_Marca
        INNER JOIN Categoria c ON c.id_Categoria = pr.produto_id_Categoria
        INNER JOIN Estoque e ON e.estoque_id_Produto = pr.id_Produto
        ORDER BY pr.nome_Produto
        """
    )
except mysql.connector.Error as erro:
    st.error(erro.msg, title="Não foi possível consultar")
    st.stop()

st.dataframe(
    linhas,
    hide_index=True,
    alt="Produtos com marca, categoria, preço e quantidades de estoque",
    column_config={
        "nome_Produto": st.column_config.TextColumn("Produto"),
        "nome_Marca": st.column_config.TextColumn("Marca"),
        "nome_Categoria": st.column_config.TextColumn("Categoria"),
        "preco_Produto": st.column_config.NumberColumn("Preço", format="R$ %.2f"),
        "quantidade_disponivel_Estoque": st.column_config.NumberColumn("Disponível", format="%d"),
        "quantidade_reservada_Estoque": st.column_config.NumberColumn("Reservada", format="%d"),
        "Estoque_minimo": st.column_config.NumberColumn("Mínimo", format="%d"),
    },
)
