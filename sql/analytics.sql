-- Most queried document types

SELECT
    ld.document_type,
    COUNT(*) AS total_queries
FROM retrieval_logs rl
JOIN legal_documents ld
ON rl.retrieved_document_id = ld.document_id
GROUP BY ld.document_type
ORDER BY total_queries DESC;


-- Low quality retrievals

SELECT
    retrieved_document_id,
    AVG(retrieval_score) AS avg_score
FROM retrieval_logs
GROUP BY retrieved_document_id
HAVING AVG(retrieval_score) < 0.60;


-- Law firms with most uploads

SELECT
    law_firm,
    COUNT(*) AS total_documents
FROM legal_documents
GROUP BY law_firm
ORDER BY total_documents DESC;


-- Slow AI responses

SELECT
    query_id,
    response_time_ms
FROM retrieval_logs
WHERE response_time_ms > 3000;