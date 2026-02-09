# SQL Queries for the application

QUERY_METRICS_SUMMARY = """
SELECT 
    COUNT(*) as total_documentos,
    COUNT(DISTINCT client_id) as total_clientes,
    COUNT(DISTINCT document_type_id) as tipos_unicos,
    SUM(CASE WHEN status = 'processed' THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as taxa_sucesso
FROM vw_fact_document;
"""

QUERY_DOCS_BY_TYPE = """
SELECT 
    dt.name as tipo_documento,
    COUNT(*) as total,
    COUNT(*) * 100.0 / (SELECT COUNT(*) FROM vw_fact_document) as percentual
FROM vw_fact_document f
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
GROUP BY dt.name
ORDER BY total DESC;
"""

QUERY_TOP_CLIENTS = """
SELECT 
    c.cnpj,
    c.razao_social,
    COUNT(*) as total_docs,
    MAX(f.processed_at) as ultimo_doc
FROM vw_fact_document f
JOIN vw_dim_client c ON f.client_id = c.id
GROUP BY c.cnpj, c.razao_social
ORDER BY total_docs DESC
LIMIT 10;
"""

QUERY_TIMELINE = """
SELECT 
    t.year,
    t.month,
    t.month_name,
    COUNT(*) as total
FROM vw_fact_document f
JOIN vw_dim_time t ON f.time_id = t.id
GROUP BY t.year, t.month, t.month_name
ORDER BY t.year, t.month;
"""

QUERY_RECENT_DOCS = """
SELECT 
    dt.name as tipo,
    c.razao_social as cliente,
    f.processed_at
FROM vw_fact_document f
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
JOIN vw_dim_client c ON f.client_id = c.id
ORDER BY f.processed_at DESC
LIMIT 5;
"""

QUERY_ALL_CLIENTS = """
SELECT id, cnpj, razao_social, segmento, porte, status 
FROM vw_dim_client 
ORDER BY razao_social;
"""

QUERY_CLIENT_DETAILS = """
SELECT * FROM vw_dim_client WHERE id = %(client_id)s
"""

QUERY_CLIENT_DOCS = """
SELECT 
    f.id as id,
    dt.name as tipo,
    t.date as data_emissao,
    f.processed_at,
    f.status
FROM vw_fact_document f
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
JOIN vw_dim_time t ON f.time_id = t.id
WHERE f.client_id = %(client_id)s
ORDER BY f.processed_at DESC
"""

QUERY_ALL_DOCS = """
SELECT 
    f.id as id,
    dt.name as tipo,
    c.razao_social as cliente,
    c.cnpj,
    t.date as data_emissao,
    f.processed_at,
    f.status
FROM vw_fact_document f
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
JOIN vw_dim_client c ON f.client_id = c.id
JOIN vw_dim_time t ON f.time_id = t.id
ORDER BY f.processed_at DESC
LIMIT 1000
"""

QUERY_DOC_DETAILS = """
SELECT 
    f.id as id,
    c.cnpj,
    c.razao_social,
    c.nome_fantasia,
    dt.name as tipo,
    t.date as data_documento,
    f.data_value,
    fi.filename as arquivo_origem,
    f.processed_at,
    f.status
FROM vw_fact_document f
LEFT JOIN vw_dim_client c ON f.client_id = c.id
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
LEFT JOIN vw_dim_time t ON f.time_id = t.id
LEFT JOIN vw_dim_file fi ON f.file_id = fi.id
WHERE f.id = %(doc_id)s
"""

QUERY_SEARCH_DOCS = """
SELECT 
    f.id as id,
    dt.name as tipo,
    c.razao_social as cliente,
    f.data_value
FROM vw_fact_document f
JOIN vw_dim_document_type dt ON f.document_type_id = dt.id
JOIN vw_dim_client c ON f.client_id = c.id
LIMIT 1000
"""
