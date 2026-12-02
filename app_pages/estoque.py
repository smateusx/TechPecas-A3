import mysql.connector
import streamlit as st

from utils.banco import ajustar_estoque, consultar
from utils.mensagens import explicar_erro_banco

st.caption("Saldo livre é o disponível menos o reservado. Abaixo do mínimo, a linha indica reposição.")

with st.expander("Menu da tabela (tradução)", icon=":material/translate:"):
    st.markdown(
        "Ao clicar no nome da coluna, o Streamlit ainda mostra o menu em inglês. "
        "O que cada opção faz:\n\n"
        "- **Sort ascending** → ordenar do menor para o maior\n"
        "- **Sort descending** → ordenar do maior para o menor\n"
        "- **Statistics** → resumo numérico da coluna\n"
        "- **Format** → tipo e casas decimais\n"
        "- **Autosize** → ajustar a largura da coluna\n"
        "- **Pin column** → deixar a coluna fixa ao rolar\n"
        "- **Hide column** → esconder a coluna\n"
        "- **Header Row** → opções da linha de título"
    )

busca = st.text_input(
    "Buscar",
    placeholder="Nome, marca ou categoria",
    help="Filtra a tabela sem sair desta tela.",
    key="busca_estoque",
)

try:
    linhas = consultar(
        """
        SELECT pr.id_Produto, pr.nome_Produto, m.nome_Marca, c.nome_Categoria, pr.preco_Produto,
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

produtos_opcoes = {
    "%s (%s)" % (linha["nome_Produto"], linha["nome_Marca"]): linha["id_Produto"]
    for linha in linhas
}

for linha in linhas:
    linha.pop("id_Produto", None)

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

st.subheader("Ajustar estoque", anchor=False)
st.caption(
    "Entrada aumenta o disponível (compra ou reposição). "
    "Saída diminui o disponível, até o saldo livre. "
    "Pedidos só reservam peças; cancelar um pedido devolve a reserva."
)

with st.form("form_ajuste_estoque", clear_on_submit=False):
    rotulo_produto = st.selectbox(
        "Produto",
        options=list(produtos_opcoes),
        help="Escolha o item do catálogo.",
        key="ajuste_produto",
    )
    with st.container(horizontal=True):
        operacao = st.radio(
            "Operação",
            options=["Entrada", "Saída"],
            horizontal=True,
            key="ajuste_operacao",
        )
        qtd_ajuste = st.number_input(
            "Quantidade",
            min_value=1,
            step=1,
            value=1,
            key="ajuste_quantidade",
        )
    aplicar = st.form_submit_button(
        "Aplicar ajuste",
        icon=":material/inventory:",
        width="stretch",
    )

if aplicar:
    id_produto = produtos_opcoes[rotulo_produto]
    try:
        novo_disp = ajustar_estoque(
            id_produto,
            qtd_ajuste,
            entrada=operacao == "Entrada",
        )
        st.success(
            "Disponível atualizado para %s unidade(s)." % novo_disp,
            title="Estoque ajustado",
            icon=":material/check_circle:",
        )
        st.rerun()
    except ValueError as erro:
        st.warning(
            str(erro),
            title="Ajuste não aplicado",
            icon=":material/warning:",
        )
    except mysql.connector.Error as erro:
        st.error(explicar_erro_banco(erro), title="Erro no banco", icon=":material/error:")
