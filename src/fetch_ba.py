import requests
import math
import time
import json
from config import BA_RAW_DIR, PROCESSED_DIR
from datetime import date

URL = "https://rest.arbeitsagentur.de/jobboerse/jobsuche-service/pc/v6/jobs"

HEADERS = {'X-API-Key': 'jobboerse-jobsuche'}

SEARCH_TERMS = ['Data Analyst',
 'Data Engineer',
 'Data Scientist',
 'Business Analyst',
 'Software Engineer',
 'Machine Learning Engineer',
 'Cloud Engineer',
 'Datenanalyst',
 'Softwareentwickler',
 'BI-Analyst',
 'Business Intelligence'
 ]

def fetch_postings(search_term):
    params = {'was': search_term, 'size': 100}
    response = requests.get(URL, params=params, headers=HEADERS)
    response.raise_for_status()
    data = response.json()
    n_pages = math.ceil(data['maxErgebnisse'] / data['size'])
    all_postings = []
    for page in range(1, n_pages + 1):
        params['page'] = page
        response = requests.get(URL, params=params, headers=HEADERS)
        response.raise_for_status()
        data = response.json()
        all_postings.extend(data['ergebnisliste'])
        print(f'page {page}/{n_pages}: {len(all_postings)} postings so far')
        time.sleep(0.5)
    return all_postings

def save_raw(search_term, postings, folder):
    filename = search_term.lower().strip().replace(' ', '_') + '.json'
    path = folder / filename
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(postings, f, ensure_ascii=False)
    return path

def main():
    folder = BA_RAW_DIR / date.today().isoformat()
    folder.mkdir(parents=True, exist_ok=True)

    for term in SEARCH_TERMS:
        postings = fetch_postings(term)
        path = save_raw(term, postings, folder)
        print(f"{term}: {len(postings)} postings saved to {path.name}")


if __name__ == "__main__":
    main()