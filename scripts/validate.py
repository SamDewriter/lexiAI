import pandas as pd
import os
import json
import numpy as np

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

#Task 2: step1 add a fuction that saves a report dictionary to JSON.

def save_quality_report(report: dict, path: str):
    # Ensure directory exists
    os.makedirs(os.path.dirname(path), exist_ok=True)

    # Converter for NumPy + Pandas types
    def convert(o):
        if isinstance(o, (np.int64, np.int32)):
            return int(o)
        if isinstance(o, (np.float64, np.float32)):
            return float(o)
        if isinstance(o, (np.bool_)):
            return bool(o)
        return str(o)

    # Write JSON file
    with open(path, "w") as f:
        json.dump(report, f, indent=4, default=convert)