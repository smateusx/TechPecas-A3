"""Textos da interface. O SQL continua em utils/banco.py."""


def explicar_erro_banco(erro):
    """Traduz a falha do MariaDB para a ação que a pessoa pode tomar."""
    codigo = getattr(erro, "errno", None)
    if codigo == 2003:
        return (
            "O MariaDB não respondeu. Deixe a máquina virtual aberta e confira "
            "o host na barra lateral. Nesta máquina o endereço é 192.168.56.101."
        )
    if codigo == 1045:
        return (
            "Usuário ou senha recusados. Ajuste os dois campos na barra lateral "
            "e clique em Testar conexão."
        )
    if codigo == 1049:
        return (
            "O banco techpecas não existe nesse servidor. Rode o script do "
            "schema antes de usar as telas."
        )
    if codigo == 1062:
        return "Já existe cliente com esse CPF ou e-mail. Use outro valor."
    return getattr(erro, "msg", None) or str(erro)
