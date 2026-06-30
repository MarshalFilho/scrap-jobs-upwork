# -*- coding: utf-8 -*-
import os
import json
import pandas as pd

# Configurações
FILE_JSON = "vagas.json"
FILE_EXCEL = "vagas_upwork.xlsx"

def calculate_statistics_by_category(df):
    summary_rows = []
    
    # Lista ordenada das 15 categorias pedidas + Outros
    order = [
        "Python",
        "Data Entry",
        "Data Scraping",
        "Machine Learning",
        "Data Analysis",
        "Artificial Intelligence",
        "Lead Generation",
        "SQL",
        "Automation",
        "API Integration",
        "Microsoft Excel",
        "Data Extraction",
        "Data Mining",
        "Web Development",
        "Project Management",
        "Outros"
    ]
    
    # Filtra apenas as categorias que existem no dataframe ou garante que todas apareçam com 0 se quiser
    # Aqui vamos processar de acordo com a ordem especificada
    categories_to_process = [cat for cat in order]
    
    # Adiciona a linha de cabeçalho informativo
    summary_rows.append({
        "Categoria": "RESUMO POR CATEGORIA",
        "Total Vagas": len(df),
        "Fixo Mín ($)": "",
        "Fixo Máx ($)": "",
        "Fixo Média ($)": "",
        "Hora Mín ($/hr)": "",
        "Hora Máx ($/hr)": "",
        "Hora Média ($/hr)": ""
    })
    
    # Processa estatísticas para cada categoria
    for cat in categories_to_process:
        df_cat = df[df['category'] == cat]
        total_cat = len(df_cat)
        
        # Filtros de tipo de contrato
        df_fixed = df_cat[df_cat['job_type'] == 'Fixed-price']
        df_hourly = df_cat[df_cat['job_type'] == 'Hourly']
        
        fixed_budgets = df_fixed['budget_min'].dropna()
        hourly_mins = df_hourly['budget_min'].dropna()
        hourly_maxs = df_hourly['budget_max'].dropna()
        hourly_avgs = df_hourly['budget_avg'].dropna()
        
        row = {
            "Categoria": cat,
            "Total Vagas": total_cat,
            "Fixo Mín ($)": f"${fixed_budgets.min():.2f}" if not fixed_budgets.empty else "N/A",
            "Fixo Máx ($)": f"${fixed_budgets.max():.2f}" if not fixed_budgets.empty else "N/A",
            "Fixo Média ($)": f"${fixed_budgets.mean():.2f}" if not fixed_budgets.empty else "N/A",
            "Hora Mín ($/hr)": f"${hourly_mins.mean():.2f}/hr" if not hourly_mins.empty else "N/A",
            "Hora Máx ($/hr)": f"${hourly_maxs.mean():.2f}/hr" if not hourly_maxs.empty else "N/A",
            "Hora Média ($/hr)": f"${hourly_avgs.mean():.2f}/hr" if not hourly_avgs.empty else "N/A"
        }
        summary_rows.append(row)
        
    # Adiciona a linha de totais globais
    df_fixed_global = df[df['job_type'] == 'Fixed-price']
    df_hourly_global = df[df['job_type'] == 'Hourly']
    fixed_global = df_fixed_global['budget_min'].dropna()
    hourly_mins_global = df_hourly_global['budget_min'].dropna()
    hourly_maxs_global = df_hourly_global['budget_max'].dropna()
    hourly_avgs_global = df_hourly_global['budget_avg'].dropna()
    
    summary_rows.append({
        "Categoria": "TOTAL GLOBAL (TODAS)",
        "Total Vagas": len(df),
        "Fixo Mín ($)": f"${fixed_global.min():.2f}" if not fixed_global.empty else "N/A",
        "Fixo Máx ($)": f"${fixed_global.max():.2f}" if not fixed_global.empty else "N/A",
        "Fixo Média ($)": f"${fixed_global.mean():.2f}" if not fixed_global.empty else "N/A",
        "Hora Mín ($/hr)": f"${hourly_mins_global.mean():.2f}/hr" if not hourly_mins_global.empty else "N/A",
        "Hora Máx ($/hr)": f"${hourly_maxs_global.mean():.2f}/hr" if not hourly_maxs_global.empty else "N/A",
        "Hora Média ($/hr)": f"${hourly_avgs_global.mean():.2f}/hr" if not hourly_avgs_global.empty else "N/A"
    })
    
    return summary_rows

def main():
    if not os.path.exists(FILE_JSON):
        print(f"ERRO: O arquivo '{FILE_JSON}' não existe. Rode primeiro 'parse_html.py'!")
        return

    print(f"Lendo '{FILE_JSON}'...")
    with open(FILE_JSON, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if not data:
        print("Nenhuma vaga encontrada no JSON.")
        return

    df = pd.DataFrame(data)

    # Criação do arquivo Excel com múltiplas planilhas (abas)
    print(f"Gerando arquivo Excel '{FILE_EXCEL}'...")
    with pd.ExcelWriter(FILE_EXCEL, engine='openpyxl') as writer:
        
        # 1. Geração da aba de Estatísticas por categoria
        stats_rows = calculate_statistics_by_category(df)
        df_stats = pd.DataFrame(stats_rows)
        df_stats.to_excel(writer, sheet_name="Resumo Geral", index=False)
        
        # 2. Geração da aba com todas as vagas
        df_all_export = df.copy()
        df_all_export['skills'] = df_all_export['skills'].apply(lambda x: ", ".join(x) if isinstance(x, list) else "")
        
        # Reordena colunas para ficar legível
        cols_order = [
            "title", "category", "job_type", "budget_min", "budget_max", 
            "budget_avg", "experience_level", "published_date", 
            "client_location", "client_spent", "client_rating", 
            "client_payment_verified", "proposals", "skills", "link", "description"
        ]
        df_all_export = df_all_export[[c for c in cols_order if c in df_all_export.columns]]
        
        # Traduz cabeçalhos
        cols_translated = {
            "title": "Título",
            "category": "Categoria",
            "job_type": "Tipo Contrato",
            "budget_min": "Orçamento Mín",
            "budget_max": "Orçamento Máx",
            "budget_avg": "Média / Único",
            "experience_level": "Experiência",
            "published_date": "Publicado em",
            "client_location": "País Cliente",
            "client_spent": "Gasto Cliente",
            "client_rating": "Avaliação Cliente",
            "client_payment_verified": "Pag. Verificado",
            "proposals": "Propostas",
            "skills": "Habilidades",
            "link": "Link Vaga",
            "description": "Descrição"
        }
        df_all_export = df_all_export.rename(columns=cols_translated)
        df_all_export.to_excel(writer, sheet_name="Todas as Vagas", index=False)

        # 3. Geração de abas específicas por categoria (apenas se houver pelo menos 1 vaga na categoria)
        for cat in df_all_export['Categoria'].unique():
            df_cat = df_all_export[df_all_export['Categoria'] == cat]
            if not df_cat.empty:
                # Excel limita nome das abas em 31 caracteres
                sheet_name = str(cat)[:31]
                df_cat.to_excel(writer, sheet_name=sheet_name, index=False)

        # Formatação das colunas para melhor legibilidade
        workbook = writer.book
        for sheet in workbook.worksheets:
            # Auto-ajustar largura das colunas
            for col in sheet.columns:
                max_len = 0
                col_letter = col[0].column_letter
                for cell in col:
                    val = str(cell.value or '')
                    # Limita a largura máxima da coluna de descrição
                    if cell.column_letter == 'P' and sheet.title != "Resumo Geral" and sheet.title != "Todas as Vagas":
                        max_len = max(max_len, min(len(val), 40))
                    else:
                        max_len = max(max_len, len(val))
                sheet.column_dimensions[col_letter].width = max(max_len + 3, 10)

    print(f"Sucesso! Excel gerado com sucesso em '{FILE_EXCEL}'.")

if __name__ == "__main__":
    main()
