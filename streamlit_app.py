import importlib

import streamlit as st

import utils.banco as _banco
from utils.mensagens import explicar_erro_banco

st.set_page_config(
    page_title="TechPeças Digital",
    page_icon=":material/storefront:",
    layout="wide",
)

st.session_state.setdefault("host", "192.168.56.101")
st.session_state.setdefault("porta", 3306)
st.session_state.setdefault("usuario", "aluno")
st.session_state.setdefault("senha_banco", "Senha123")

pagina = st.navigation(
    {
        "": [
            st.Page(
                "app_pages/dashboard.py",
                title="Dashboard",
                icon=":material/dashboard:",
                default=True,
                url_path="",
                help="Resumo de clientes, pedidos, faturamento e estoque abaixo do mínimo.",
            ),
        ],
        ":material/menu:": [
            st.Page(
                "app_pages/pedidos.py",
                title="Pedidos",
                icon=":material/receipt_long:",
                url_path="pedidos",
                help="Lista os pedidos por status e data. Cancelar pede confirmação e devolve o estoque reservado.",
            ),
            st.Page(
                "app_pages/cliente.py",
                title="Cadastrar cliente",
                icon=":material/person_add:",
                help="Grava cliente, um telefone e um endereço juntos. Se um dado falhar, nada é salvo.",
            ),
            st.Page(
                "app_pages/novo_pedido.py",
                title="Novo pedido",
                icon=":material/shopping_cart:",
                help="Abre um pedido com o preço de hoje e reserva o estoque. O endereço tem de ser do cliente.",
            ),
            st.Page(
                "app_pages/estoque.py",
                title="Produtos e estoque",
                icon=":material/inventory_2:",
                help="Mostra preço, marca, categoria e saldo. O saldo livre é o disponível menos o reservado.",
            ),
        ],
    },
    position="top",
)

st.title(pagina.title, icon=pagina.icon)

with st.sidebar:
    st.header("Conexão com o banco", icon=":material/database:")
    st.caption(
        "O painel e as telas do menu usam estes dados. O banco é sempre techpecas."
    )
    st.text_input(
        "Host",
        key="host",
        help="Endereço da máquina virtual nesta rede. O padrão é 192.168.56.101. A janela do VirtualBox precisa ficar aberta.",
    )
    st.number_input(
        "Porta",
        min_value=1,
        max_value=65535,
        step=1,
        key="porta",
        help="O MariaDB escuta na porta 3306.",
    )
    st.text_input(
        "Usuário",
        key="usuario",
        help="Usuário criado na máquina virtual. O padrão é aluno.",
    )
    st.text_input(
        "Senha",
        type="password",
        key="senha_banco",
        help="Senha do usuário do banco. O padrão da VM é Senha123.",
    )
    st.caption(
        "Destino atual: %s:%s, banco techpecas."
        % (st.session_state.host, int(st.session_state.porta))
    )
    if st.button("Testar conexão", icon=":material/database:", width="stretch"):
        consultar = _banco.consultar

        try:
            linhas = consultar("SELECT DATABASE() AS banco")
            st.session_state.conexao_ok = True
            st.session_state.conexao_msg = "Conectado ao banco %s." % linhas[0]["banco"]
        except Exception as erro:
            st.session_state.conexao_ok = False
            st.session_state.conexao_msg = explicar_erro_banco(erro)
    if "conexao_msg" in st.session_state:
        if st.session_state.conexao_ok:
            st.success(st.session_state.conexao_msg, title="Conexão ok", icon=":material/check_circle:")
        else:
            st.error(st.session_state.conexao_msg, title="Não conectou", icon=":material/error:")
    with st.expander("Ajuda", icon=":material/help:"):
        st.markdown(
            "1. Confira a conexão antes de gravar.\n"
            "2. No menu, cadastre o cliente e depois abra o pedido.\n"
            "3. Cancelar não apaga o pedido: o status vira Cancelado e o estoque reservado volta.\n"
            "4. O preço do item fica o da hora da venda, mesmo que o catálogo mude depois."
        )

importlib.reload(_banco)
pagina.run()
