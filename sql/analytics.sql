-- Feedback rate by law firm
SELECT
    law_firm,
    COUNT(*) AS total_retrievals,
    SUM(CASE WHEN user_feedback = 'Helpful' THEN 1 ELSE 0 END) AS helpful_count,
    ROUND(
        100.0 * SUM(CASE WHEN user_feedback = 'Helpful' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS helpfulness_percentage
FROM retrieval_logs rl
JOIN legal_documents ld
ON rl.retrieved_document_id = ld.document_id
GROUP BY law_firm
ORDER BY helpfulness_percentage ASC;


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


-- Feedback rate by law firm
SELECT
    ld.law_firm,
    COUNT(*) AS total_retrievals,
    SUM(CASE WHEN rl.user_feedback = 'Helpful' THEN 1 ELSE 0 END) AS helpful_count,
    ROUND(
        100.0 * SUM(CASE WHEN rl.user_feedback = 'Helpful' THEN 1 ELSE 0 END) / COUNT(*),
        2
    ) AS helpfulness_percentage
FROM retrieval_logs rl
JOIN legal_documents ld
ON rl.retrieved_document_id = ld.document_id
GROUP BY ld.law_firm
ORDER BY helpfulness_percentage ASC;

 --Documents with no retrieval activity
SELECT
    ld.document_id,
    ld.law_firm,
    ld.document_type,
    ld.upload_date
FROM legal_documents ld
LEFT JOIN retrieval_logs rl
ON ld.document_id = rl.retrieved_document_id
WHERE rl.retrieved_document_id IS NULL;


--Chunk quality by document type
SELECT
    ld.document_type,
    COUNT(*)AS total_chunks,
    AVG(c.extraction_confidence) AS avg_confidence,
    ROUND(AVG(CASE WHEN c.token_count > 2000 THEN 100.0 ELSE 0 END), 2) AS oversized_percentage
FROM extracted_chunks c
JOIN legal_documents ld USING (document_id)
GROUP BY ld.document_type
ORDER BY avg_confidence ASC;