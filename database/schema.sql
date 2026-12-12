
PRAGMA foreign_keys = ON;

-- =========================================
-- 1. PRODUTOS
-- =========================================

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,
    normalized_name TEXT,

    category TEXT,
    description TEXT,

    -- Gancho editorial: qual problema o produto resolve?
    problem_solved TEXT,

    -- Potencial visual de demonstração: nota de 1 a 5
    visual_score INTEGER
        CHECK (
            visual_score IS NULL
            OR visual_score BETWEEN 1 AND 5
        ),

    -- Etapa de avaliação editorial
    status TEXT NOT NULL DEFAULT 'candidate'
        CHECK (
            status IN (
                'candidate',
                'approved',
                'produced',
                'discarded'
            )
        ),

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);


-- =========================================
-- 2. OFERTAS
-- =========================================

CREATE TABLE IF NOT EXISTS offers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    product_id INTEGER NOT NULL,

    -- Shopee ou Mercado Livre
    platform TEXT NOT NULL,

    -- Identificador original da oferta na plataforma
    external_id TEXT NOT NULL,

    shop_id TEXT,
    shop_name TEXT,
    shop_type TEXT,

    product_url TEXT,
    affiliate_url TEXT,
    image_url TEXT,

    offer_type TEXT,

    currency TEXT DEFAULT 'BRL',

    first_seen TEXT DEFAULT CURRENT_TIMESTAMP,
    last_seen TEXT DEFAULT CURRENT_TIMESTAMP,

    active INTEGER NOT NULL DEFAULT 1
        CHECK (active IN (0, 1)),

    -- Evita cadastrar a mesma oferta duas vezes
    UNIQUE(platform, external_id),

    FOREIGN KEY(product_id)
        REFERENCES products(id)
        ON DELETE RESTRICT
);


-- =========================================
-- 3. HISTÓRICO DE OFERTAS
-- =========================================

CREATE TABLE IF NOT EXISTS offer_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    offer_id INTEGER NOT NULL,

    observed_at TEXT DEFAULT CURRENT_TIMESTAMP,

    price_min REAL,
    price_max REAL,

    commission_rate REAL,
    commission_amount REAL,

    sales INTEGER,
    rating REAL,
    discount_rate REAL,

    -- Resposta original da API em formato JSON
    raw_json TEXT,

    FOREIGN KEY(offer_id)
        REFERENCES offers(id)
        ON DELETE CASCADE
);


-- =========================================
-- 4. POSTS E TESTES EDITORIAIS
-- =========================================

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    offer_id INTEGER NOT NULL,

    -- Exemplo: Instagram, TikTok, YouTube
    platform TEXT NOT NULL,

    post_url TEXT,

    -- Identificador para rastrear a origem do clique
    tracking_tag TEXT,

    -- Tempo gasto na produção do conteúdo
    production_minutes INTEGER DEFAULT 0
        CHECK (production_minutes >= 0),

    -- Resultados acumulados
    clicks INTEGER DEFAULT 0
        CHECK (clicks >= 0),

    approved_sales INTEGER DEFAULT 0
        CHECK (approved_sales >= 0),

    earned_commission REAL DEFAULT 0
        CHECK (earned_commission >= 0),

        -- Controle da automação
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (
            status IN (
                'pending',
                'generated',
                'uploaded',
                'processing',
                'publishing',
                'published',
                'failed'
            )
        ),

    external_post_id TEXT,
    container_id TEXT,
    image_url TEXT,
    caption TEXT,
    error_message TEXT,

    published_at TEXT,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(offer_id)
        REFERENCES offers(id)
        ON DELETE RESTRICT
);


-- =========================================
-- 5. ÍNDICES
-- =========================================

-- Pesquisa de ofertas por plataforma
CREATE INDEX IF NOT EXISTS idx_offers_platform
ON offers(platform);

-- Pesquisa de ofertas por produto
CREATE INDEX IF NOT EXISTS idx_offers_product
ON offers(product_id);

-- Busca do histórico mais recente por oferta
CREATE INDEX IF NOT EXISTS idx_snapshots_offer_date
ON offer_snapshots(offer_id, observed_at DESC);

-- Pesquisa de posts por oferta
CREATE INDEX IF NOT EXISTS idx_posts_offer
ON posts(offer_id);

-- Pesquisa de produtos por status editorial
CREATE INDEX IF NOT EXISTS idx_products_status
ON products(status);

-- Busca auxiliar para deduplicação de produtos
CREATE INDEX IF NOT EXISTS idx_products_normalized_name
ON products(normalized_name);


-- =========================================
-- 6. TRIGGERS DE ATUALIZAÇÃO
-- =========================================

CREATE TRIGGER IF NOT EXISTS trg_products_updated_at
AFTER UPDATE OF
    name,
    normalized_name,
    category,
    description,
    problem_solved,
    visual_score,
    status
ON products
FOR EACH ROW
BEGIN
    UPDATE products
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.id;
END;


CREATE TRIGGER IF NOT EXISTS trg_posts_updated_at
AFTER UPDATE OF
    offer_id,
    platform,
    post_url,
    tracking_tag,
    production_minutes,
    clicks,
    approved_sales,
    earned_commission,
    published_at
ON posts
FOR EACH ROW
BEGIN
    UPDATE posts
    SET updated_at = CURRENT_TIMESTAMP
    WHERE id = NEW.id;
END;


-- =========================================
-- 7. VIEW ANALÍTICA
-- =========================================

-- Cruza produtos, ofertas ativas e último snapshot.
-- Produtos descartados não aparecem na consulta.

CREATE VIEW IF NOT EXISTS v_top_opportunities AS
SELECT
    p.id AS product_id,
    p.name AS product_name,
    p.category,
    p.problem_solved,
    p.visual_score,
    p.status,

    o.id AS offer_id,
    o.platform,
    o.shop_name,
    o.affiliate_url,

    s.price_min,
    s.price_max,
    s.commission_rate,
    s.commission_amount,
    s.sales,
    s.rating,
    s.discount_rate,
    s.observed_at AS last_snapshot_at

FROM products p

JOIN offers o
    ON o.product_id = p.id
    AND o.active = 1

JOIN offer_snapshots s
    ON s.id = (
        SELECT id
        FROM offer_snapshots
        WHERE offer_id = o.id
        ORDER BY observed_at DESC, id DESC
        LIMIT 1
    )

WHERE p.status != 'discarded';

CREATE INDEX IF NOT EXISTS
    idx_posts_offer_platform_status
ON posts (
    offer_id,
    platform,
    status
);

CREATE UNIQUE INDEX IF NOT EXISTS
    idx_posts_external_id
ON posts (
    platform,
    external_post_id
)
WHERE external_post_id IS NOT NULL;

-- =========================================
-- FIM DO SCHEMA
-- =========================================