import json
import pandas as pd
from config import BA_RAW_DIR, PROCESSED_DIR

def latest_raw_folder():
    folders = [p for p in BA_RAW_DIR.iterdir() if p.is_dir()]
    return max(folders)

def load_raw(folder):
    all_postings = []
    for path in folder.glob('*.json'):
        with open(path, 'r', encoding='utf-8') as f:
            postings = json.load(f)
        for posting in postings:
            posting['search_term'] = path.stem
            all_postings.append(posting)
    return pd.DataFrame(all_postings)

DATA_ROLES = {'Data Analyst', 'Data Scientist', 'Data Engineer'}

def assign_role(title):
    if not isinstance(title, str):
        return None
    t = title.lower().replace('-', ' ')   # 'Data-Analyst' → 'data analyst'

    if 'machine learning' in t or 'ml engineer' in t:
        role = 'Machine Learning Engineer'
    elif 'data engineer' in t:
        role = 'Data Engineer'
    elif 'data scientist' in t:
        role = 'Data Scientist'
    elif 'data analyst' in t or 'datenanalyst' in t:
        role = 'Data Analyst'
    elif 'business analyst' in t or 'bi analyst' in t or 'business intelligence' in t:
        role = 'Business Analyst'
    elif 'cloud engineer' in t:
        role = 'Cloud Engineer'
    elif ('software engineer' in t or 'softwareentwickler' in t
         or 'software entwickler' in t or 'softwareingenieur' in t
         or 'developer' in t or 'java entwickler' in t
         or 'fullstack' in t or 'full stack' in t):
        role = 'Software Engineer'
    else:
        return None

    if 'senior' in t and role in DATA_ROLES:
        role = 'Senior ' + role
    return role

POSTING_COLUMNS = {
    'referenznummer': 'job_id',
    'stellenangebotsTitel': 'job_title',
    'job_title_short': 'job_title_short',
    'firma': 'company_name',
    'datumErsteVeroeffentlichung': 'job_posted_date',
    'homeofficemoeglich': 'job_work_from_home',
    'arbeitszeitVollzeit': 'job_full_time',
}

def build_postings(df):
    matched = df[df['job_title_short'].notna()]
    postings = matched[list(POSTING_COLUMNS)].rename(columns=POSTING_COLUMNS)
    postings['job_posted_date'] = pd.to_datetime(postings['job_posted_date'])
    postings['job_work_from_home'] = postings['job_work_from_home'].fillna(False)
    postings['job_full_time'] = postings['job_full_time'].fillna(False)
    return postings

LOCATION_COLUMNS = {
    'adresse.plz': 'postal_code',
    'adresse.ort': 'city',
    'adresse.region': 'state',
    'adresse.land': 'country',
    'breite': 'latitude',
    'laenge': 'longitude',
}

def build_locations(df, job_ids):
    locs = df[df['referenznummer'].isin(job_ids)][['referenznummer', 'stellenlokationen']]
    locs = locs.explode('stellenlokationen').dropna(subset=['stellenlokationen'])
    details = pd.json_normalize(locs['stellenlokationen'].tolist())
    details = details.reindex(columns=list(LOCATION_COLUMNS)).rename(columns=LOCATION_COLUMNS)
    details.insert(0, 'job_id', locs['referenznummer'].to_numpy())
    return details

def save_to_parq(ba_postings, ba_locations):
    ba_postings.to_parquet(PROCESSED_DIR / 'ba_postings.parquet', index=False)
    ba_locations.to_parquet(PROCESSED_DIR / 'ba_locations.parquet', index=False)

def main():
    folder = latest_raw_folder()
    print(f'Reading raw files from {folder.name}')
    df = load_raw(folder)

    df = df.drop_duplicates('referenznummer')
    df['job_title_short'] = df['stellenangebotsTitel'].apply(assign_role)
    print(df['job_title_short'].value_counts(dropna=False))

    ba_postings = build_postings(df)
    ba_locations = build_locations(df, ba_postings['job_id'])
    save_to_parq(ba_postings, ba_locations)
    print(f'Saved ba_postings ({len(ba_postings):,} rows) and ba_locations ({len(ba_locations):,} rows)')


if __name__ == '__main__':
    main()
