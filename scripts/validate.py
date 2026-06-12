import pandas as pd
import json
from pathlib import Path

VALID_DOCUMENT_TYPES = [
    'Employment',
    'NDA',
    'Contract',
    'Tax',
    'Compliance',
    'SLA'
]


def validate_documents(df):
    report = {}

    report['duplicate_count'] = df.duplicated().sum()

    report['missing_jurisdiction'] = (
        df['jurisdiction']
        .isnull()
        .sum()
    )

    report['invalid_document_types'] = (
        ~df['document_type']
        .isin(VALID_DOCUMENT_TYPES)
    ).sum()

    report['missing_titles'] = (
        df['document_title']
        .isnull()
        .sum()
    )

    report['invalid_file_sizes'] = (
        df['file_size_mb'] <= 0
    ).sum()

    report['future_dates'] = (
        pd.to_datetime(df['upload_date'], errors='coerce') > pd.Timestamp.now()
    ).sum()

    return report


def validate_chunks(df):
    report = {}

    report['oversized_chunks'] = (
        df['token_count'] > 2000
    ).sum()

    report['low_confidence_chunks'] = (
        df['extraction_confidence'] < 0.70
    ).sum()

    report['invalid_confidence'] = (
        df['extraction_confidence'] > 1.0
    ).sum()

    report['empty_chunk_text'] = (
        df['chunk_text'].isnull() | (df['chunk_text'].str.strip() == '')
    ).sum()

    return report


def validate_retrieval_logs(logs_df, documents_df):
    report = {}

    valid_ids = set(documents_df['document_id'])

    report['orphaned_references'] = (
        ~logs_df['retrieved_document_id'].isin(valid_ids)
    ).sum()

    report['invalid_scores'] = (
        (logs_df['retrieval_score'] < 0) | (logs_df['retrieval_score'] > 1.0)
    ).sum()

    VALID_FEEDBACK = {'Helpful', 'Not Helpful'}
    report['dirty_feedback'] = (
        ~logs_df['user_feedback'].isin(VALID_FEEDBACK)
    ).sum()

    report['invalid_response_times'] = (
        logs_df['response_time_ms'] <= 0
    ).sum()

    return report

# function to save a data quality report
def save_quality_report(report: dict, path: str):
    Path(path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(path, "w") as f:
        json.dump(
            report,
            f,
            indent=4,
            default=str
        )