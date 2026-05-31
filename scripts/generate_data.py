import argparse #Task 5 requirement
import os #Task 4 requirement

import pandas as pd
import random
from faker import Faker
from datetime import timedelta
from tqdm import tqdm

fake = Faker()

VALID_DOCUMENT_TYPES = [
    'Employment', 'NDA', 'Contract', 'Tax', 'Compliance', 'SLA'
]

# Case variants, typos, and junk values that need normalising
DIRTY_DOCUMENT_TYPES = [
    'employment', 'EMPLOYMENT', 'Employmentt', 'employ ment',
    'nda', 'N.D.A.', 'NDA ', ' NDA',
    'contract', 'CONTRCT', 'Contarct',
    'tax', 'TAX', 'compliance', 'COMPLIANCE', 'Complience',
    'sla', 'S.L.A.', 'SLA ',
    'Other', 'N/A', 'Unknown', 'Legal', 'Agreement',
]

LAW_FIRMS = [
    'Adeyemi & Co', 'Sterling Legal', 'Prime Attorneys',
    'Tunde Chambers', 'Crestview Legal'
]

# Trailing spaces, wrong capitalisation, abbreviations
DIRTY_LAW_FIRMS = [
    'adeyemi & co', 'ADEYEMI & CO', 'Adeyemi & co.',
    'sterling legal', 'Sterling Legal ', ' Sterling Legal',
    'prime attorneys', 'Prime Attorney',
    'tunde chambers', 'TUNDE CHAMBERS',
    'crestview legal', 'Crestview Legal.',
]

VALID_JURISDICTIONS = ['Lagos', 'Abuja', 'Rivers', 'Kano', 'Ogun']

DIRTY_JURISDICTIONS = [
    None, 'N/A', 'Unknown', '', ' ', 'n/a', 'LAGOS', 'lagos',
    'London', 'New York', 'Other', 'International',
]

UPLOAD_CHANNELS = ['Portal', 'API', 'Email']

TITLE_TEMPLATES = {
    'Employment': [
        "Employment Agreement – {name} and {company}",
        "Staff Contract for {name} – {company}",
        "Appointment Letter: {title} – {company}",
    ],
    'NDA': [
        "Non-Disclosure Agreement between {company1} and {company2}",
        "Confidentiality Agreement – {company1}",
        "Mutual NDA: {company1} & {company2}",
    ],
    'Contract': [
        "Service Contract – {company}",
        "Vendor Agreement: {company1} and {company2}",
        "Procurement Contract – {company}",
    ],
    'Tax': [
        "{year} Corporate Tax Return – {company}",
        "VAT Filing Q{quarter} {year} – {company}",
        "Annual Tax Assessment – {company} {year}",
    ],
    'Compliance': [
        "Compliance Report – {regulation} – {company}",
        "Regulatory Audit – {company} {year}",
        "AML Compliance Review – {company}",
    ],
    'SLA': [
        "Service Level Agreement – {company1} & {company2}",
        "SLA Amendment – {company} – {year}",
        "Uptime Guarantee Contract – {company}",
    ],
}


def _make_title(doc_type):
    base = doc_type if doc_type in TITLE_TEMPLATES else random.choice(list(TITLE_TEMPLATES.keys()))
    template = random.choice(TITLE_TEMPLATES[base])
    return template.format(
        name=fake.name(),
        company=fake.company(),
        company1=fake.company(),
        company2=fake.company(),
        title=fake.job(),
        year=random.randint(2020, 2025),
        quarter=random.randint(1, 4),
        regulation=random.choice(['NDPR', 'CAMA 2020', 'CBN Guidelines', 'FIRS Regulations']),
    )


def generate_documents(num_rows=100000):
    data = []

    for i in tqdm(range(num_rows), desc='Generating documents'):
        doc_year = random.choices(
            [2021, 2022, 2023, 2024, 2025], weights=[5, 15, 30, 35, 15]
        )[0]
        doc_id = f'LGL-{doc_year}-{i + 1:05d}'

        # 75% valid type, 25% dirty variant
        document_type = (
            random.choice(VALID_DOCUMENT_TYPES)
            if random.random() < 0.75
            else random.choice(DIRTY_DOCUMENT_TYPES)
        )

        # 80% clean firm name, 20% dirty
        law_firm = (
            random.choice(LAW_FIRMS)
            if random.random() < 0.80
            else random.choice(DIRTY_LAW_FIRMS)
        )

        # 65% valid jurisdiction, 35% dirty/missing
        jurisdiction = (
            random.choice(VALID_JURISDICTIONS)
            if random.random() < 0.65
            else random.choice(DIRTY_JURISDICTIONS)
        )

        # 92% realistic title, 5% null, 3% generic nonsense
        r = random.random()
        if r < 0.92:
            title = _make_title(document_type)
        elif r < 0.97:
            title = None
        else:
            title = fake.sentence(nb_words=5)

        # 95% historical, 5% future dates (data-entry errors)
        upload_date = (
            fake.date_time_between(start_date='-2y', end_date='now')
            if random.random() < 0.95
            else fake.date_time_between(start_date='now', end_date='+1y')
        )

        # 94% valid size, 3% zero, 3% negative
        r2 = random.random()
        if r2 < 0.94:
            file_size = round(random.uniform(0.5, 15), 2)
        elif r2 < 0.97:
            file_size = 0.0
        else:
            file_size = round(random.uniform(-5, 0), 2)

        # Skewed channel distribution (Portal dominates)
        upload_channel = random.choices(UPLOAD_CHANNELS, weights=[60, 30, 10])[0]

        data.append({
            'document_id': doc_id,
            'law_firm': law_firm,
            'document_title': title,
            'document_type': document_type,
            'upload_date': upload_date,
            'jurisdiction': jurisdiction,
            'file_size_mb': file_size,
            'upload_channel': upload_channel,
        })

    df = pd.DataFrame(data)

    # Exact duplicates
    exact_dupes = df.sample(1500)

    # Near-duplicates: same content, new IDs, timestamp shifted by a few hours
    near_dupes = df.sample(500).copy()
    near_dupes['document_id'] = [
        f'LGL-{random.choice([2021, 2022, 2023, 2024, 2025])}-{num_rows + j + 1:05d}'
        for j in range(500)
    ]
    near_dupes['upload_date'] = near_dupes['upload_date'].apply(
        lambda d: d + timedelta(hours=random.randint(1, 48))
    )

    df = pd.concat([df, exact_dupes, near_dupes], ignore_index=True)
    df.to_csv('raw_data/legal_documents.csv', index=False)
    return df


def generate_chunks(documents_df):
    rows = []
    unique_docs = documents_df.drop_duplicates(subset=['document_id'])

    for _, row in tqdm(unique_docs.iterrows(), total=len(unique_docs), desc='Generating chunks'):
        file_size = row['file_size_mb']
        if pd.isna(file_size) or file_size <= 0:
            num_chunks = random.randint(1, 3)
        else:
            base = max(2, round(file_size / 1.5))
            num_chunks = max(1, base + random.randint(-1, 2))

        for _ in range(num_chunks):

            # Bimodal confidence: mostly high, a tail of low/invalid (>1)
            r = random.random()
            if r < 0.60:
                confidence = round(random.uniform(0.75, 1.0), 2)
            elif r < 0.80:
                confidence = round(random.uniform(0.50, 0.75), 2)
            elif r < 0.95:
                confidence = round(random.uniform(0.30, 0.50), 2)
            else:
                confidence = round(random.uniform(1.01, 1.20), 2)  # impossible value

            # Token count: valid, oversized, and near-zero
            r2 = random.random()
            if r2 < 0.70:
                token_count = random.randint(100, 1500)
            elif r2 < 0.85:
                token_count = random.randint(1500, 2500)   # oversized
            elif r2 < 0.92:
                token_count = random.randint(2500, 5000)   # very oversized
            else:
                token_count = random.randint(0, 10)        # near-empty

            # Chunk text: mostly valid, some null/empty
            r3 = random.random()
            if r3 < 0.95:
                chunk_text = fake.text(max_nb_chars=500)
            elif r3 < 0.97:
                chunk_text = None
            else:
                chunk_text = ''

            rows.append({
                'chunk_id': fake.uuid4(),
                'document_id': row['document_id'],
                'chunk_text': chunk_text,
                'page_number': random.randint(1, 20),
                'token_count': token_count,
                'extraction_confidence': confidence,
            })

    chunks_df = pd.DataFrame(rows)
    chunks_df.to_csv('raw_data/extracted_chunks.csv', index=False)
    return chunks_df


def generate_retrieval_logs(documents_df, num_queries=50000):
    rows = []

    VALID_FEEDBACK = ['Helpful', 'Not Helpful']
    DIRTY_FEEDBACK = [
        'helpful', 'HELPFUL', 'not helpful', 'NOT HELPFUL',
        'Yes', 'No', 'N/A', 'Maybe', '1', '0', None, '',
    ]

    unique_docs = documents_df.drop_duplicates(subset=['document_id'])
    valid_doc_ids = unique_docs['document_id'].tolist()

    for i in tqdm(range(num_queries), desc='Generating retrieval logs'):
        # 4% orphaned references — documents that have been deleted or never existed
        if random.random() < 0.04:
            year = random.randint(2018, 2020)
            seq = random.randint(90000, 99999)
            retrieved_doc_id = f'LGL-{year}-{seq:05d}'
        else:
            retrieved_doc_id = random.choice(valid_doc_ids)

        # Score: mostly valid, some > 1 or negative
        r = random.random()
        if r < 0.93:
            retrieval_score = round(random.uniform(0.3, 1.0), 2)
        elif r < 0.96:
            retrieval_score = round(random.uniform(1.01, 1.50), 2)   # out of range high
        else:
            retrieval_score = round(random.uniform(-0.30, 0), 2)      # out of range low

        # Feedback correlated with score, 12% chance of dirty variant
        clamped = max(0.0, min(retrieval_score, 1.0))
        helpful_prob = (clamped - 0.3) / 0.7

        if random.random() < 0.12:
            user_feedback = random.choice(DIRTY_FEEDBACK)
        else:
            user_feedback = 'Helpful' if random.random() < helpful_prob else 'Not Helpful'

        # Response time: normal, very slow, negative, or zero
        r2 = random.random()
        if r2 < 0.90:
            response_time_ms = random.randint(100, 3000)
        elif r2 < 0.94:
            response_time_ms = random.randint(3000, 30000)  # outlier slow
        elif r2 < 0.97:
            response_time_ms = random.randint(-500, -1)     # invalid
        else:
            response_time_ms = 0

        rows.append({
            'query_id': f'QRY{i + 1}',
            'user_question': fake.sentence(nb_words=12),
            'retrieved_document_id': retrieved_doc_id,
            'retrieval_score': retrieval_score,
            'user_feedback': user_feedback,
            'response_time_ms': response_time_ms,
        })

    logs_df = pd.DataFrame(rows)
    logs_df.to_csv('raw_data/retrieval_logs.csv', index=False)
    return logs_df


if __name__ == '__main__':

    # Task 5: — Accept command-line arguments
    # Add CLI arguments
    parser = argparse.ArgumentParser(description="Generate synthetic legal datasets.")

    parser.add_argument(
        "--documents",
        type=int,
        default=100000,
        help="Number of base document rows to generate"
    )

    parser.add_argument(
        "--queries",
        type=int,
        default=50000,
        help="Number of retrieval log entries to generate"
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="raw_data",
        help="Directory to write generated CSV files"
    )

    args = parser.parse_args()

    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Generate datasets
    docs = generate_documents(args.documents)
    chunks = generate_chunks(docs)
    logs = generate_retrieval_logs(docs, num_queries=args.queries)

    # Save CSVs
    docs.to_csv(f"{args.output_dir}/legal_documents.csv", index=False)
    chunks.to_csv(f"{args.output_dir}/extracted_chunks.csv", index=False)
    logs.to_csv(f"{args.output_dir}/retrieval_logs.csv", index=False)

    print("Dirty synthetic datasets generated successfully.")
