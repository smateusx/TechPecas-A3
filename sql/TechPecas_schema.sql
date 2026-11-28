-- =====================================================================
-- TechPeças Digital - Loja e-commerce de peças de computador
-- Script gerado a partir do modelo Loja_e-commerce_A3_1.mwb (MySQL Workbench)
-- =====================================================================

DROP DATABASE IF EXISTS techpecas;
CREATE DATABASE techpecas DEFAULT CHARACTER SET utf8mb4;
USE techpecas;

-- Tabela Cliente
CREATE TABLE `Cliente` (
  `id_Cliente` INT NOT NULL AUTO_INCREMENT,
  `nome_Cliente` VARCHAR(90) NOT NULL,
  `CPF_Cliente` VARCHAR(11) NOT NULL,
  `dt_nascimento_Cliente` DATE NOT NULL,
  `sexo_Cliente` ENUM(
        'Masculino', 'Feminino', 'Outro',
        'Prefiro não informar') NOT NULL,
  `email_Cliente` VARCHAR(90) NOT NULL,
  `senha_Cliente` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`id_Cliente`),
  UNIQUE INDEX `CPF_Cliente_UNIQUE` (`CPF_Cliente`),
  UNIQUE INDEX `email_Cliente_UNIQUE` (`email_Cliente`)
) ENGINE = InnoDB;

-- Tabela Telefone
CREATE TABLE `Telefone` (
  `id_Telefone` INT NOT NULL AUTO_INCREMENT,
  `numero_Telefone` VARCHAR(20) NOT NULL,
  `tipo_Telefone` VARCHAR(20) NOT NULL,
  `Telefone_id_Cliente` INT NOT NULL,
  PRIMARY KEY (`id_Telefone`),
  INDEX `fk_Telefone_Cliente_idx` (`Telefone_id_Cliente`),
  CONSTRAINT `fk_Telefone_Cliente`
    FOREIGN KEY (`Telefone_id_Cliente`)
    REFERENCES `Cliente` (`id_Cliente`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Endereco
CREATE TABLE `Endereco` (
  `id_Endereco` INT NOT NULL AUTO_INCREMENT,
  `CEP_Endereco` VARCHAR(9) NOT NULL,
  `numero_Endereco` VARCHAR(10) NOT NULL,
  `rua_Endereco` VARCHAR(200) NOT NULL,
  `complemento_Endereco` VARCHAR(100) NULL,
  `bairro_Endereco` VARCHAR(100) NOT NULL,
  `cidade_Endereco` VARCHAR(40) NOT NULL,
  `estado_Endereco` CHAR(2) NOT NULL,
  `Endereco_id_Cliente` INT NOT NULL,
  PRIMARY KEY (`id_Endereco`),
  INDEX `fk_Endereco_Cliente1_idx` (`Endereco_id_Cliente`),
  CONSTRAINT `fk_Endereco_Cliente1`
    FOREIGN KEY (`Endereco_id_Cliente`)
    REFERENCES `Cliente` (`id_Cliente`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Categoria
CREATE TABLE `Categoria` (
  `id_Categoria` INT NOT NULL AUTO_INCREMENT,
  `nome_Categoria` VARCHAR(60) NOT NULL,
  `id_Categoria_Pai` INT NULL,
  PRIMARY KEY (`id_Categoria`),
  INDEX `fk_Categoria_Categoria1_idx` (`id_Categoria_Pai`),
  CONSTRAINT `fk_Categoria_Categoria1`
    FOREIGN KEY (`id_Categoria_Pai`)
    REFERENCES `Categoria` (`id_Categoria`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Marca
CREATE TABLE `Marca` (
  `id_Marca` INT NOT NULL AUTO_INCREMENT,
  `nome_Marca` VARCHAR(60) NOT NULL,
  PRIMARY KEY (`id_Marca`),
  UNIQUE INDEX `nome_Marca_UNIQUE` (`nome_Marca`)
) ENGINE = InnoDB;

-- Tabela Produto
CREATE TABLE `Produto` (
  `id_Produto` INT NOT NULL AUTO_INCREMENT,
  `nome_Produto` VARCHAR(150) NOT NULL,
  `descricao_Produto` TEXT NULL,
  `preco_Produto` DECIMAL(10,2) NOT NULL,
  `produto_id_Categoria` INT NOT NULL,
  `produto_id_Marca` INT NOT NULL,
  PRIMARY KEY (`id_Produto`),
  INDEX `fk_Produto_Categoria1_idx` (`produto_id_Categoria`),
  INDEX `fk_Produto_Marca1_idx` (`produto_id_Marca`),
  CONSTRAINT `fk_Produto_Categoria1`
    FOREIGN KEY (`produto_id_Categoria`)
    REFERENCES `Categoria` (`id_Categoria`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_Produto_Marca1`
    FOREIGN KEY (`produto_id_Marca`)
    REFERENCES `Marca` (`id_Marca`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Estoque
CREATE TABLE `Estoque` (
  `estoque_id_Produto` INT NOT NULL,
  `quantidade_disponivel_Estoque` INT NOT NULL DEFAULT 0,
  `quantidade_reservada_Estoque` INT NOT NULL DEFAULT 0,
  `Estoque_minimo` INT NOT NULL DEFAULT 0,
  `data_atualizacao` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`estoque_id_Produto`),
  CONSTRAINT `fk_Estoque_Produto1`
    FOREIGN KEY (`estoque_id_Produto`)
    REFERENCES `Produto` (`id_Produto`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Pedido
CREATE TABLE `Pedido` (
  `id_Pedido` INT NOT NULL AUTO_INCREMENT,
  `data_Pedido` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `status_Pedido` ENUM(
        'Aguardando pagamento', 'Pago', 'Em separação',
        'Enviado', 'Entregue', 'Cancelado') NOT NULL DEFAULT 'Aguardando pagamento',
  `valor_do_frete_Pedido` DECIMAL(10,2) NOT NULL,
  `valor_Pedido` DECIMAL(10,2) NOT NULL,
  `observacao_Pedido` VARCHAR(255) NULL,
  `pedido_id_Cliente` INT NOT NULL,
  `pedido_id_Endereco` INT NOT NULL,
  PRIMARY KEY (`id_Pedido`),
  INDEX `fk_Pedido_Cliente1_idx` (`pedido_id_Cliente`),
  INDEX `fk_Pedido_Endereco1_idx` (`pedido_id_Endereco`),
  CONSTRAINT `fk_Pedido_Cliente1`
    FOREIGN KEY (`pedido_id_Cliente`)
    REFERENCES `Cliente` (`id_Cliente`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_Pedido_Endereco1`
    FOREIGN KEY (`pedido_id_Endereco`)
    REFERENCES `Endereco` (`id_Endereco`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Itempedido
CREATE TABLE `Itempedido` (
  `preco_unitario_Item` DECIMAL(10,2) NOT NULL,
  `quantidade_Item` INT NOT NULL,
  `Pedido_id_Pedido` INT NOT NULL,
  `Produto_id_Produto` INT NOT NULL,
  PRIMARY KEY (`Pedido_id_Pedido`, `Produto_id_Produto`),
  INDEX `fk_Itempedido_Produto1_idx` (`Produto_id_Produto`),
  CONSTRAINT `fk_Itempedido_Pedido1`
    FOREIGN KEY (`Pedido_id_Pedido`)
    REFERENCES `Pedido` (`id_Pedido`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_Itempedido_Produto1`
    FOREIGN KEY (`Produto_id_Produto`)
    REFERENCES `Produto` (`id_Produto`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `chk_Itempedido_quantidade` CHECK (`quantidade_Item` > 0)
) ENGINE = InnoDB;

-- Tabela Transportadora
CREATE TABLE `Transportadora` (
  `id_Transportadora` INT NOT NULL AUTO_INCREMENT,
  `nome_Transportadora` VARCHAR(90) NOT NULL,
  `CNPJ_Transportadora` VARCHAR(14) NOT NULL,
  `telefone_Transportadora` VARCHAR(20) NULL,
  `email_Transportadora` VARCHAR(90) NULL,
  `site_de_rastreio_Transportadora` VARCHAR(255) NULL,
  PRIMARY KEY (`id_Transportadora`),
  UNIQUE INDEX `CNPJ_Transportador_UNIQUE` (`CNPJ_Transportadora`)
) ENGINE = InnoDB;

-- Tabela Pagamentos
CREATE TABLE `Pagamento` (
  `id_Pagamentos` INT NOT NULL AUTO_INCREMENT,
  `forma_de_Pagamento` ENUM(
        'Cartão de crédito', 'Cartão de débito', 'Pix',
        'Boleto') NULL,
  `numero_parcela_Pagamento` TINYINT NULL,
  `status_Pagamento` ENUM('Pendente', 'Aprovado', 'Recusado', 'Estornado') NULL,
  `data_Pagamento` DATETIME NULL,
  `data_vencimento_Pagamento` DATE NULL,
  `valor_Pagamento` DECIMAL(10,2) NOT NULL,
  `pagamento_id_Pedido` INT NOT NULL,
  PRIMARY KEY (`id_Pagamentos`),
  INDEX `fk_Pagamentos_Pedido1_idx` (`pagamento_id_Pedido`),
  CONSTRAINT `fk_Pagamentos_Pedido1`
    FOREIGN KEY (`pagamento_id_Pedido`)
    REFERENCES `Pedido` (`id_Pedido`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Entrega
CREATE TABLE `Entrega` (
  `id_Entrega` INT NOT NULL AUTO_INCREMENT,
  `previsao_Entrega` DATE NOT NULL,
  `codigo_rastreio_Entrega` VARCHAR(50) NOT NULL,
  `data_envio_Entrega` DATETIME NULL,
  `data_Entrega` DATETIME NULL,
  `status_Entrega` ENUM(
        'Pedido entregue', 'Pedido não entregue',
        'Aguardando envio', 'Em trânsito', 'Entregue',
        'Devolvida') NULL DEFAULT 'Aguardando envio',
  `entrega_id_Pedido` INT NOT NULL,
  `entrega_id_Transportadora` INT NOT NULL,
  PRIMARY KEY (`id_Entrega`),
  INDEX `fk_Entrega_Pedido1_idx` (`entrega_id_Pedido`),
  INDEX `fk_Entrega_Transportadora1_idx` (`entrega_id_Transportadora`),
  CONSTRAINT `fk_Entrega_Pedido1`
    FOREIGN KEY (`entrega_id_Pedido`)
    REFERENCES `Pedido` (`id_Pedido`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_Entrega_Transportadora1`
    FOREIGN KEY (`entrega_id_Transportadora`)
    REFERENCES `Transportadora` (`id_Transportadora`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela Fornecedor
CREATE TABLE `Fornecedor` (
  `id_Fornecedor` INT NOT NULL AUTO_INCREMENT,
  `razao_social_Fornecedor` VARCHAR(120) NOT NULL,
  `nome_fantasia_Fornecedor` VARCHAR(90) NOT NULL,
  `CNPJ_Fornecedor` CHAR(14) NOT NULL,
  `telefone_Fornecedor` VARCHAR(20) NOT NULL,
  `email_Fornecedor` VARCHAR(90) NOT NULL,
  `ativo_Fornecedor` TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (`id_Fornecedor`),
  UNIQUE INDEX `CNPJ_Fornecedor_UNIQUE` (`CNPJ_Fornecedor`)
) ENGINE = InnoDB;

-- Tabela Compra
CREATE TABLE `Compra` (
  `id_Compra` INT NOT NULL AUTO_INCREMENT,
  `data_Compra` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `data_recebimento_Compra` DATETIME NULL,
  `numero_Nota_Fiscal_Compra` VARCHAR(44) NULL,
  `status_Compra` ENUM(
        'Solicitada', 'Recebida parcialmente', 'Recebida',
        'Cancelada') NOT NULL DEFAULT 'Solicitada',
  `compra_id_Fornecedor` INT NOT NULL,
  PRIMARY KEY (`id_Compra`),
  INDEX `fk_Compra_Fornecedor1_idx` (`compra_id_Fornecedor`),
  CONSTRAINT `fk_Compra_Fornecedor1`
    FOREIGN KEY (`compra_id_Fornecedor`)
    REFERENCES `Fornecedor` (`id_Fornecedor`)
    ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE = InnoDB;

-- Tabela ItemCompra
CREATE TABLE `ItemCompra` (
  `id_ItemCompra` INT NOT NULL AUTO_INCREMENT,
  `quantidade_Comprada` INT NOT NULL,
  `custo_unitario` DECIMAL(10,2) NOT NULL,
  `itemcompra_id_Compra` INT NOT NULL,
  `itemcompra_id_Produto` INT NOT NULL,
  PRIMARY KEY (`id_ItemCompra`),
  INDEX `fk_ItemCompra_Compra1_idx` (`itemcompra_id_Compra`),
  INDEX `fk_ItemCompra_Produto1_idx` (`itemcompra_id_Produto`),
  CONSTRAINT `fk_ItemCompra_Compra1`
    FOREIGN KEY (`itemcompra_id_Compra`)
    REFERENCES `Compra` (`id_Compra`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `fk_ItemCompra_Produto1`
    FOREIGN KEY (`itemcompra_id_Produto`)
    REFERENCES `Produto` (`id_Produto`)
    ON DELETE NO ACTION ON UPDATE NO ACTION,
  CONSTRAINT `chk_ItemCompra_quantidade` CHECK (`quantidade_Comprada` > 0)
) ENGINE = InnoDB;
