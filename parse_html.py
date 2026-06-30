# -*- coding: utf-8 -*-
import os
import json
import re
import glob
from bs4 import BeautifulSoup

# Configurações
FOLDER_PAGINAS = "paginas"
FILE_JSON = "vagas.json"

CATEGORIES = {
    "PYTHON": "Python",
    "DATA_ENTRY": "Data Entry",
    "DATA_SCRAPING": "Data Scraping",
    "MACHINE_LEARNING": "Machine Learning",
    "DATA_ANALYSIS": "Data Analysis",
    "ARTIFICIAL_INTELLIGENCE": "Artificial Intelligence",
    "LEAD_GENERATION": "Lead Generation",
    "SQL": "SQL",
    "AUTOMATION": "Automation",
    "API_INTEGRATION": "API Integration",
    "MICROSOFT_EXCEL": "Microsoft Excel",
    "DATA_EXTRACTION": "Data Extraction",
    "DATA_MINING": "Data Mining",
    "WEB_DEVELOPMENT": "Web Development",
    "PROJECT_MANAGEMENT": "Project Management",
    "OUTROS": "Outros"
}       

def categorize_job(title, description, skills):
    title_lower = title.lower()
    desc_lower = description.lower()
    skills_lower = [s.lower() for s in skills]

    def has_terms(terms):
        return any(term in title_lower or term in desc_lower for term in terms) or \
               any(any(term in s for term in terms) for s in skills_lower)

    # 1. Machine Learning (Alta prioridade)
    if has_terms(["machine learning", "deep learning", "neural network", "computer vision", "nlp"]):
        return CATEGORIES["MACHINE_LEARNING"]

    # 2. Artificial Intelligence
    if has_terms(["artificial intelligence", " ai ", "ai tool", "llm", "gpt", "openai", "claude", "langchain", "copilot", "gemini"]):
        # Caso contenha " ai ", "ai" isolado ou os outros termos de IA
        return CATEGORIES["ARTIFICIAL_INTELLIGENCE"]
    # Caso IA esteja no começo ou fim do título ou skills
    if "ai" in skills_lower or title_lower.startswith("ai ") or title_lower.endswith(" ai"):
        return CATEGORIES["ARTIFICIAL_INTELLIGENCE"]

    # 3. Data Scraping
    if has_terms(["scraping", "scraper", "scrapy", "beautifulsoup", "selenium", "playwright", "puppeteer"]):
        return CATEGORIES["DATA_SCRAPING"]

    # 4. Data Extraction
    if has_terms(["extraction", "extract", "extractor"]):
        return CATEGORIES["DATA_EXTRACTION"]

    # 5. Data Mining
    if has_terms(["mining", "data mining"]):
        return CATEGORIES["DATA_MINING"]

    # 6. Data Analysis
    if has_terms(["data analysis", "analytics", "analyst", "power bi", "powerbi", "tableau", "looker", "dashboard", "dax"]):
        return CATEGORIES["DATA_ANALYSIS"]

    # 7. Python
    if has_terms(["python", "pandas", "numpy", "django", "flask", "fastapi"]):
        return CATEGORIES["PYTHON"]

    # 8. Lead Generation
    if has_terms(["lead generation", "leads", "lead list", "email list", "list building", "prospect research", "outreach"]):
        return CATEGORIES["LEAD_GENERATION"]

    # 9. Data Entry
    if has_terms(["data entry", "transcription", "typing", "copy paste", "copy-paste", "virtual assistant", "administrative support"]):
        return CATEGORIES["DATA_ENTRY"]

    # 10. SQL
    if has_terms(["sql", "database", "postgresql", "mysql", "mongodb", "oracle db"]):
        return CATEGORIES["SQL"]

    # 11. Automation
    if has_terms(["automation", "automate", "zapier", "make.com", "n8n", "workflow"]):
        return CATEGORIES["AUTOMATION"]

    # 12. API Integration
    if has_terms(["api", "apis", "webhook", "rest api"]):
        return CATEGORIES["API_INTEGRATION"]

    # 13. Microsoft Excel
    if has_terms(["excel", "spreadsheet", "google sheets", "vba", "macro"]):
        return CATEGORIES["MICROSOFT_EXCEL"]

    # 14. Web Development
    if has_terms(["web development", "web developer", "frontend", "backend", "html", "css", "javascript", "react", "node"]):
        return CATEGORIES["WEB_DEVELOPMENT"]

    # 15. Project Management
    if has_terms(["project manager", "project management", "scrum", "agile", "pmp"]):
        return CATEGORIES["PROJECT_MANAGEMENT"]

    return CATEGORIES["OUTROS"]

def parse_single_html(html_path):
    print(f"Lendo o arquivo: {html_path}...")
    with open(html_path, 'r', encoding='utf-8', errors='ignore') as f:
        html_content = f.read()

    soup = BeautifulSoup(html_content, 'html.parser')
    
    articles = soup.find_all('article', class_=lambda c: c and 'job-tile' in c)
    if not articles:
        articles = soup.find_all('article', attrs={"data-ev-job-uid": True})

    jobs = []
    for article in articles:
        # 1. Título e Link
        title_link = article.find(attrs={"data-test": "job-tile-title-link"})
        if not title_link:
            continue
        title = title_link.get_text(strip=True).replace('\n', ' ')
        title = re.sub(r'\s+', ' ', title)
        
        link = title_link.get('href', '')
        if link.startswith('/'):
            link = "https://www.upwork.com" + link

        # 2. Data de publicação
        pub_date_el = article.find(attrs={"data-test": "job-pubilshed-date"})
        pub_date = ""
        if pub_date_el:
            pub_date = pub_date_el.get_text(strip=True)
            if "•" in pub_date:
                pub_date = pub_date.split("•")[0].strip()
            elif "Proposals:" in pub_date:
                pub_date = pub_date.split("Proposals:")[0].strip()

        # 3. Número de Propostas
        proposals_el = article.find(attrs={"data-test": "proposals-tier"})
        proposals = proposals_el.get_text(strip=True) if proposals_el else ""
        if not proposals and pub_date_el and "Proposals:" in pub_date_el.get_text():
            txt = pub_date_el.get_text()
            match = re.search(r'Proposals:\s*(.*)', txt)
            if match:
                proposals = match.group(1).strip()

        # 4. Tipo de Trabalho e Orçamento
        job_type = "Unknown"
        budget_min = None
        budget_max = None

        type_el = article.find(attrs={"data-test": "job-type-label"})
        if type_el:
            type_text = type_el.get_text(strip=True)
            if "Hourly" in type_text:
                job_type = "Hourly"
                prices = re.findall(r'\$([0-9,.]+)', type_text)
                if len(prices) >= 2:
                    budget_min = float(prices[0].replace(',', ''))
                    budget_max = float(prices[1].replace(',', ''))
                elif len(prices) == 1:
                    budget_min = float(prices[0].replace(',', ''))
                    budget_max = budget_min
            elif "Fixed" in type_text:
                job_type = "Fixed-price"
                fixed_el = article.find(attrs={"data-test": "is-fixed-price"})
                if fixed_el:
                    prices = re.findall(r'\$([0-9,.]+)', fixed_el.get_text())
                    if prices:
                        budget_min = float(prices[0].replace(',', ''))
                        budget_max = budget_min

        # 5. Nível de Experiência
        exp_el = article.find(attrs={"data-test": "experience-level"})
        exp_level = exp_el.get_text(strip=True) if exp_el else ""

        # 6. Descrição da Vaga
        desc_wrapper = article.find(class_=lambda c: c and 'air3-line-clamp' in c)
        if not desc_wrapper:
            desc_wrapper = article.find(attrs={"id": lambda i: i and 'air3-line-clamp' in i})
        description = desc_wrapper.get_text(strip=True) if desc_wrapper else ""
        description = re.sub(r'\s+', ' ', description)

        # 7. Localização do Cliente
        loc_el = article.find(attrs={"data-test": "location"})
        location = ""
        if loc_el:
            location = loc_el.get_text(strip=True)
            if location.startswith("Location"):
                location = location[len("Location"):].strip()

        # 8. Gasto Total do Cliente
        spent_el = article.find(attrs={"data-test": "total-spent"})
        total_spent = spent_el.get_text(strip=True) if spent_el else ""
        if total_spent.endswith("spent"):
            total_spent = total_spent[:-5].strip()

        # 9. Nota do Cliente (Rating)
        rating = None
        rating_el = article.find(attrs={"data-test": "feedback-rating"})
        if rating_el:
            sr_text = rating_el.find(class_="sr-only")
            if sr_text:
                rating_text = sr_text.get_text(strip=True)
                match = re.search(r'([0-9.]+)\s*out of', rating_text)
                if match:
                    rating = float(match.group(1))
            
            if rating is None:
                parent = rating_el.parent
                if parent:
                    tooltip = parent.find(attrs={"data-test": "popper"})
                    if tooltip:
                        txt = tooltip.get_text()
                        match = re.search(r'([0-9.]+)\s*Stars?', txt)
                        if match:
                            rating = float(match.group(1))

        # 10. Pagamento Verificado
        verified_el = article.find(attrs={"data-test": "payment-verified"})
        payment_verified = True if verified_el else False

        # 11. Habilidades/Tags
        skills = []
        token_els = article.find_all(attrs={"data-test": "token"})
        for token_el in token_els:
            skills.append(token_el.get_text(strip=True))

        # 12. Categorizar
        category = categorize_job(title, description, skills)

        jobs.append({
            "title": title,
            "link": link,
            "published_date": pub_date,
            "proposals": proposals,
            "job_type": job_type,
            "budget_min": budget_min,
            "budget_max": budget_max,
            "budget_avg": (budget_min + budget_max) / 2 if budget_min is not None and budget_max is not None else None,
            "experience_level": exp_level,
            "description": description,
            "client_location": location,
            "client_spent": total_spent,
            "client_rating": rating,
            "client_payment_verified": payment_verified,
            "skills": skills,
            "category": category
        })
    return jobs

def main():
    if not os.path.exists(FOLDER_PAGINAS):
        os.makedirs(FOLDER_PAGINAS)
        print(f"Pasta '{FOLDER_PAGINAS}' criada. Coloque seus arquivos HTML nela!")
        return

    html_files = glob.glob(os.path.join(FOLDER_PAGINAS, "*.html"))
    if not html_files:
        print(f"Nenhum arquivo HTML encontrado na pasta '{FOLDER_PAGINAS}'. Adicione os arquivos lá!")
        return

    all_jobs = []
    seen_links = set()
    duplicates_count = 0

    print(f"Encontrados {len(html_files)} arquivo(s) HTML na pasta '{FOLDER_PAGINAS}'. Iniciando processamento...\n")

    for file_path in html_files:
        try:
            jobs_from_file = parse_single_html(file_path)
            for job in jobs_from_file:
                if job['link'] not in seen_links:
                    seen_links.add(job['link'])
                    all_jobs.append(job)
                else:
                    duplicates_count += 1
        except Exception as e:
            print(f"Erro ao processar o arquivo {file_path}: {e}")

    if all_jobs:
        with open(FILE_JSON, 'w', encoding='utf-8') as f:
            json.dump(all_jobs, f, indent=2, ensure_ascii=False)
        print(f"\nProcessamento concluído!")
        print(f"- Total de vagas extraídas (únicas): {len(all_jobs)}")
        print(f"- Vagas duplicadas ignoradas: {duplicates_count}")
        print(f"- Dados salvos em: '{FILE_JSON}'")
        print("\nAgora você pode rodar 'python generate_excel.py' para atualizar o arquivo Excel.")
    else:
        print("Nenhuma vaga pôde ser extraída dos arquivos HTML.")

if __name__ == "__main__":
    main()
