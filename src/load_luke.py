import pandas as pd
import ast
from config import RAW_DIR, PROCESSED_DIR


def load_raw():
    df = pd.read_csv(RAW_DIR / 'job_postings_flat.csv')
    df['job_posted_date'] = pd.to_datetime(df['job_posted_date'])
    df['job_skills'] = df['job_skills'].apply(lambda x: ast.literal_eval(x) if pd.notna(x) else x)
    df['job_type_skills'] = df['job_type_skills'].apply(lambda x: ast.literal_eval(x) if pd.notna(x) else x)
    return df

def add_job_id(df):
    df.insert(0, "job_id", range(1, len(df) + 1))
    return df

def make_postings(df):
    postings = df.drop(columns=['job_skills', 'job_type_skills'])
    return postings

def make_posting_skills(df):
    posting_skills = (df[['job_id','job_skills']]
    .explode('job_skills')
    .dropna(subset=['job_skills'])
    .rename(columns={'job_skills': 'skill'})
    .reset_index(drop=True))   
    return posting_skills

def make_skill_categories(df):
    rows = []
    for d in df['job_type_skills'].dropna():
        for category, skills in d.items():
            for skill in skills:
                rows.append((skill, category))
    skill_categories = pd.DataFrame(rows, columns=['skill', 'category']).drop_duplicates('skill').reset_index(drop=True) # 4 skills have two categories, decided to keep the frist, so skill remains unique
    return skill_categories

def save_tables(postings, posting_skills, skill_categories):
    postings.to_parquet(PROCESSED_DIR / 'postings.parquet', index=False)
    posting_skills.to_parquet(PROCESSED_DIR / 'posting_skills.parquet', index=False)
    skill_categories.to_parquet(PROCESSED_DIR / 'skill_categories.parquet', index=False)



if __name__ == "__main__":
    df = load_raw()
    df = add_job_id(df)
    postings = make_postings(df)
    posting_skills = make_posting_skills(df)
    skill_categories = make_skill_categories(df)
    save_tables(postings, posting_skills, skill_categories)
    print("Saved 3 tables to", PROCESSED_DIR)