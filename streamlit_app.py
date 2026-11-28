import streamlit as st

st.set_page_config(page_title="TechPeças Digital", layout="wide")

st.session_state.setdefault("host", "127.0.0.1")
st.session_state.setdefault("porta", 3306)
st.session_state.setdefault("usuario", "root")
st.session_state.setdefault("senha_banco", "")

pagina = st.navigation(
    [
        st.Page(
            "app_pages/pedidos.py",
            title="Pedidos",
            icon=":material/receipt_long:",
            default=True,
            help=(
                "Lista os pedidos por status e data. O cancelamento é lógico "
                "e devolve a quantidade reservada ao estoque."
            ),
        ),
        st.Page(
            "app_pages/cliente.py",
            title="Cadastrar cliente",
            icon=":material/person_add:",
            help=(
                "Grava cliente, um telefone e um endereço na mesma transação. "
                "Se um INSERT falhar, nada fica pela metade."
            ),
        ),
        st.Page(
            "app_pages/novo_pedido.py",
            title="Novo pedido",
            icon=":material/shopping_cart:",
            help=(
                "Abre um pedido com o preço de hoje e reserva o estoque. "
                "O endereço de entrega precisa ser do próprio cliente."
            ),
        ),
        st.Page(
            "app_pages/estoque.py",
            title="Produtos e estoque",
            icon=":material/inventory_2:",
            help=(
                "Mostra preço, marca, categoria e saldo de cada produto, "
                "incluindo o que já está reservado em pedidos."
            ),
        ),
    ],
    position="top",
)

st.title(pagina.title, icon=pagina.icon)

with st.sidebar:
    st.header("Conexão com o MySQL")
    st.text_input("Host", key="host")
    st.number_input("Porta", min_value=1, max_value=65535, step=1, key="porta")
    st.text_input("Usuário", key="usuario")
    st.text_input("Senha", type="password", key="senha_banco")
    st.caption("Banco: techpecas. Quem usa a VM troca só o host.")
    if st.button("Testar conexão", icon=":material/database:"):
        from utils.banco import consultar

        try:
            linhas = consultar("SELECT DATABASE() AS banco")
            st.success("Conectado em %s." % linhas[0]["banco"], title="Conexão ok")
        except Exception as erro:
            mensagem = getattr(erro, "msg", None) or str(erro)
            st.error(mensagem, title="Não conectou")

pagina.run()
