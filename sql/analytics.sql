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


  # TASK 7 — NEW ANALYTICS QUERIES


/*  # Feedback rate by law firm
      - Total retrievals
      - Helpful count
      - Helpfulness percentage
      - Ordered by helpfulness ascending (worst first)
       */

SELECT
    d.law_firm,
    COUNT(r.query_id) AS total_retrievals,
    SUM(CASE WHEN r.user_feedback = 'Helpful' THEN 1 ELSE 0 END) AS helpful_count,
    ROUND(
        SUM(CASE WHEN r.user_feedback = 'Helpful' THEN 1 ELSE 0 END)::numeric
        / NULLIF(COUNT(r.query_id), 0) * 100, 2
    ) AS helpfulness_percentage
FROM legal_documents d
LEFT JOIN retrieval_logs r
    ON d.document_id = r.retrieved_document_id
GROUP BY d.law_firm
ORDER BY helpfulness_percentage ASC;


/* # Documents with no retrieval activity
 - Documents that never appear in retrieval_logs
    */

SELECT
    d.document_id,
    d.law_firm,
    d.document_type,
    d.upload_date
FROM legal_documents d
LEFT JOIN retrieval_logs r
    ON d.document_id = r.retrieved_document_id
WHERE r.retrieved_document_id IS NULL
ORDER BY d.upload_date;


/* # Chunk quality by document type
      - Total chunks
      - Average extraction confidence
      - Oversized chunk rate (token_count > 2000)
      - Ordered by avg confidence ascending
    */
    
SELECT
    d.document_type,
    COUNT(c.chunk_id) AS total_chunks,
    ROUND(AVG(c.extraction_confidence), 3) AS avg_confidence,
    ROUND(
        SUM(CASE WHEN c.token_count > 2000 THEN 1 ELSE 0 END)::numeric
        / NULLIF(COUNT(c.chunk_id), 0) * 100, 2
    ) AS oversized_rate_percentage
FROM legal_documents d
JOIN extracted_chunks c
    ON d.document_id = c.document_id
GROUP BY d.document_type
ORDER BY avg_confidence ASC;
