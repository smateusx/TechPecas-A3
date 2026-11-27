-- =====================================================================
-- TechPeças Digital — consultas de gestão
-- Rodar depois de sql/02_dml.sql
-- =====================================================================

USE techpecas;

-- 1. Faturamento por produto.
-- Responde ao pedido que era uma célula de texto e não permitia somar venda por item.
-- Pedido cancelado fica de fora.
SELECT
    pr.id_Produto,
    pr.nome_Produto,
    SUM(ip.quantidade_Item) AS quantidade_vendida,
    SUM(ip.quantidade_Item * ip.preco_unitario_Item) AS faturamento
FROM Itempedido ip
INNER JOIN Produto pr ON pr.id_Produto = ip.Produto_id_Produto
INNER JOIN Pedido p ON p.id_Pedido = ip.Pedido_id_Pedido
WHERE p.status_Pedido <> 'Cancelado'
GROUP BY pr.id_Produto, pr.nome_Produto
ORDER BY faturamento DESC;

-- 2. Itens mais vendidos, incluindo o que só apareceu em pedido cancelado.
SELECT
    pr.nome_Produto,
    SUM(ip.quantidade_Item) AS quantidade_vendida
FROM Itempedido ip
INNER JOIN Produto pr ON pr.id_Produto = ip.Produto_id_Produto
GROUP BY pr.id_Produto, pr.nome_Produto
ORDER BY quantidade_vendida DESC, pr.nome_Produto;

-- 3. Pedidos de novembro de 2026, por status.
-- É o relatório que a diretoria montava em dias a partir de planilhas.
SELECT
    p.status_Pedido,
    COUNT(*) AS quantidade_pedidos,
    SUM(p.valor_Pedido) AS valor_total
FROM Pedido p
WHERE p.data_Pedido >= '2026-11-01'
  AND p.data_Pedido < '2026-12-01'
GROUP BY p.status_Pedido
ORDER BY quantidade_pedidos DESC;

-- 4. Estoque abaixo do mínimo.
-- Mostra o produto que o site pode vender sem ter peça no depósito.
SELECT
    pr.id_Produto,
    pr.nome_Produto,
    e.quantidade_disponivel_Estoque,
    e.quantidade_reservada_Estoque,
    e.Estoque_minimo
FROM Estoque e
INNER JOIN Produto pr ON pr.id_Produto = e.estoque_id_Produto
WHERE e.quantidade_disponivel_Estoque < e.Estoque_minimo
ORDER BY pr.nome_Produto;

-- 5. Pedido quitado ou em aberto.
-- Compara o valor do pedido com a soma dos pagamentos aprovados.
-- O boleto pendente da Ana não entra na soma.
SELECT
    p.id_Pedido,
    c.nome_Cliente,
    p.status_Pedido,
    p.valor_Pedido,
    COALESCE(SUM(
        CASE WHEN pg.status_Pagamento = 'Aprovado' THEN pg.valor_Pagamento ELSE 0 END
    ), 0) AS total_aprovado,
    CASE
        WHEN COALESCE(SUM(
            CASE WHEN pg.status_Pagamento = 'Aprovado' THEN pg.valor_Pagamento ELSE 0 END
        ), 0) >= p.valor_Pedido THEN 'Quitado'
        ELSE 'Em aberto'
    END AS situacao_financeira
FROM Pedido p
INNER JOIN Cliente c ON c.id_Cliente = p.pedido_id_Cliente
LEFT JOIN Pagamento pg ON pg.pagamento_id_Pedido = p.id_Pedido
GROUP BY p.id_Pedido, c.nome_Cliente, p.status_Pedido, p.valor_Pedido
ORDER BY p.id_Pedido;

-- 6. Onde está o pedido: cliente, rastreio, transportadora e situação da entrega.
-- Pedido sem entrega aparece mesmo assim, com as colunas de rastreio vazias.
SELECT
    p.id_Pedido,
    c.nome_Cliente,
    p.status_Pedido,
    e.codigo_rastreio_Entrega,
    e.status_Entrega,
    t.nome_Transportadora,
    e.previsao_Entrega
FROM Pedido p
INNER JOIN Cliente c ON c.id_Cliente = p.pedido_id_Cliente
LEFT JOIN Entrega e ON e.entrega_id_Pedido = p.id_Pedido
LEFT JOIN Transportadora t ON t.id_Transportadora = e.entrega_id_Transportadora
ORDER BY p.id_Pedido;

-- 7. Quais clientes compraram quais categorias.
-- A planilha antiga não ligava cliente, pedido e categoria.
SELECT
    c.nome_Cliente,
    cat.nome_Categoria,
    SUM(ip.quantidade_Item) AS quantidade
FROM Cliente c
INNER JOIN Pedido p ON p.pedido_id_Cliente = c.id_Cliente
INNER JOIN Itempedido ip ON ip.Pedido_id_Pedido = p.id_Pedido
INNER JOIN Produto pr ON pr.id_Produto = ip.Produto_id_Produto
INNER JOIN Categoria cat ON cat.id_Categoria = pr.produto_id_Categoria
WHERE p.status_Pedido <> 'Cancelado'
GROUP BY c.id_Cliente, c.nome_Cliente, cat.id_Categoria, cat.nome_Categoria
ORDER BY c.nome_Cliente, cat.nome_Categoria;

-- 8. Produto sem venda efetiva.
-- LEFT JOIN: a fonte nunca entrou num pedido; a placa só entrou num pedido cancelado.
SELECT
    pr.id_Produto,
    pr.nome_Produto
FROM Produto pr
LEFT JOIN Itempedido ip ON ip.Produto_id_Produto = pr.id_Produto
LEFT JOIN Pedido p
    ON p.id_Pedido = ip.Pedido_id_Pedido
   AND p.status_Pedido <> 'Cancelado'
WHERE p.id_Pedido IS NULL
GROUP BY pr.id_Produto, pr.nome_Produto
ORDER BY pr.nome_Produto;
