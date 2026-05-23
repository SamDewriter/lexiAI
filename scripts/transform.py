import pandas as pd

VALID_DOCUMENT_TYPES = [
    'Employment', 'NDA', 'Contract', 'Tax', 'Compliance', 'SLA'
]

VALID_JURISDICTIONS = ['Lagos', 'Abuja', 'Rivers', 'Kano', 'Ogun']

VALID_FEEDBACK = {'Helpful', 'Not Helpful'}

# Maps normalised (stripped, lowercased) dirty values to canonical types
DOCUMENT_TYPE_MAPPING = {
    # Employment
    'employment': 'Employment',
    'employmentt': 'Employment',
    'employ ment': 'Employment',
    # NDA
    'nda': 'NDA',
    'n.d.a.': 'NDA',
    'n.d.a': 'NDA',
    'non disclosure': 'NDA',
    # Contract
    'contract': 'Contract',
    'contrct': 'Contract',
    'contarct': 'Contract',
    # Tax
    'tax': 'Tax',
    # Compliance
    'compliance': 'Compliance',
    'complience': 'Compliance',
    # SLA
    'sla': 'SLA',
    's.l.a.': 'SLA',
}

# Maps normalised dirty feedback values to canonical labels
FEEDBACK_MAPPING = {
    'helpful': 'Helpful',
    'yes': 'Helpful',
    '1': 'Helpful',
    'not helpful': 'Not Helpful',
    'no': 'Not Helpful',
    '0': 'Not Helpful',
}


def _normalise_document_type(series):
    stripped = series.str.strip().str.lower()
    # Map known dirty variants, then title-case anything already valid
    mapped = stripped.map(DOCUMENT_TYPE_MAPPING)
    # Where mapping found nothing, try the original stripped+title value
    fallback = series.str.strip().str.title()
    result = mapped.combine_first(fallback)
    return result


def _normalise_jurisdiction(series):
    cleaned = series.str.strip()
    # Blank strings and sentinel strings → NaN so we can unify null handling
    cleaned = cleaned.replace({'': pd.NA, 'N/A': pd.NA, 'n/a': pd.NA,
                               'Unknown': pd.NA, 'Other': pd.NA})
    # Title-case so 'LAGOS' / 'lagos' → 'Lagos'
    cleaned = cleaned.str.title()
    # Foreign / unrecognised jurisdictions → NaN
    cleaned = cleaned.where(cleaned.isin(VALID_JURISDICTIONS), other=pd.NA)
    return cleaned.fillna('Unknown')


def clean_documents(df):
    df = df.drop_duplicates()

    df['document_type'] = _normalise_document_type(df['document_type'])
    # Drop rows whose type still can't be mapped to a valid value
    df = df[df['document_type'].isin(VALID_DOCUMENT_TYPES)]

    df['law_firm'] = df['law_firm'].str.strip().str.title()

    df['upload_date'] = pd.to_datetime(df['upload_date'], errors='coerce')
    # Drop future dates (data-entry errors) and unparseable values
    df = df[df['upload_date'] <= pd.Timestamp.now()]
    df = df.dropna(subset=['upload_date'])

    df['jurisdiction'] = _normalise_jurisdiction(df['jurisdiction'])

    # Drop zero / negative file sizes
    df = df[df['file_size_mb'] > 0]

    return df


def clean_chunks(df):
    # Drop impossible confidence values before applying the threshold
    df = df[df['extraction_confidence'] <= 1.0]
    df = df[df['extraction_confidence'] >= 0.70]

    df = df[df['token_count'] <= 2000]

    # Drop null or empty chunk text
    df = df[df['chunk_text'].notna()]
    df = df[df['chunk_text'].str.strip() != '']

    df['chunk_word_count'] = df['chunk_text'].str.split().str.len()

    return df


def clean_retrieval_logs(df, valid_doc_ids=None):
    # Drop out-of-range scores
    df = df[(df['retrieval_score'] >= 0) & (df['retrieval_score'] <= 1.0)]

    # Normalise feedback to canonical values
    df['user_feedback'] = df['user_feedback'].fillna('').str.strip().str.lower()
    df['user_feedback'] = df['user_feedback'].map(FEEDBACK_MAPPING).combine_first(
        df['user_feedback'].str.title()
    )
    df = df[df['user_feedback'].isin(VALID_FEEDBACK)]

    # Drop invalid response times
    df = df[df['response_time_ms'] > 0]

    # Explicitly drop orphaned references when a valid ID set is provided;
    # otherwise build_training_dataset's inner join handles them silently.
    if valid_doc_ids is not None:
        df = df[df['retrieved_document_id'].isin(valid_doc_ids)]

    return df


def build_training_dataset(documents_df, chunks_df):
    merged = chunks_df.merge(documents_df, on='document_id', how='inner')
    return merged