import mysql.connector
import streamlit as st

from utils.banco import consultar
from utils.mensagens import explicar_erro_banco

st.caption("Saldo livre é o disponível menos o reservado. Abaixo do mínimo, a linha indica reposição.")

busca = st.text_input(
    "Buscar",
    placeholder="Nome, marca ou categoria",
    help="Filtra a tabela sem sair desta tela.",
    key="busca_estoque",
)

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
    st.error(explicar_erro_banco(erro), title="Não foi possível consultar", icon=":material/error:")
    st.stop()

for linha in linhas:
    livre = linha["quantidade_disponivel_Estoque"] - linha["quantidade_reservada_Estoque"]
    linha["saldo_livre"] = livre
    linha["situacao"] = "Abaixo do mínimo" if livre < linha["Estoque_minimo"] else "Ok"

if busca.strip():
    termo = busca.strip().casefold()
    linhas = [
        linha for linha in linhas
        if termo in linha["nome_Produto"].casefold()
        or termo in linha["nome_Marca"].casefold()
        or termo in linha["nome_Categoria"].casefold()
    ]

abaixo = sum(1 for linha in linhas if linha["situacao"] == "Abaixo do mínimo")
with st.container(horizontal=True):
    st.metric("Produtos na lista", len(linhas))
    st.metric("Abaixo do mínimo", abaixo)

if not linhas:
    st.info(
        "Nenhum produto com esse texto. Apague a busca para ver o catálogo inteiro.",
        title="Sem resultados",
        icon=":material/search_off:",
    )
    st.stop()

if abaixo:
    st.warning(
        "%s produto(s) desta lista estão com saldo livre menor que o mínimo." % abaixo,
        title="Reposição",
        icon=":material/warning:",
    )

st.dataframe(
    linhas,
    hide_index=True,
    alt="Produtos com marca, categoria, preço, estoque e situação",
    column_config={
        "nome_Produto": st.column_config.TextColumn("Produto"),
        "nome_Marca": st.column_config.TextColumn("Marca"),
        "nome_Categoria": st.column_config.TextColumn("Categoria"),
        "preco_Produto": st.column_config.NumberColumn("Preço", format="R$ %.2f"),
        "quantidade_disponivel_Estoque": st.column_config.NumberColumn("Disponível", format="%d"),
        "quantidade_reservada_Estoque": st.column_config.NumberColumn("Reservada", format="%d"),
        "saldo_livre": st.column_config.NumberColumn("Livre", format="%d"),
        "Estoque_minimo": st.column_config.NumberColumn("Mínimo", format="%d"),
        "situacao": st.column_config.TextColumn("Situação"),
    },
)
