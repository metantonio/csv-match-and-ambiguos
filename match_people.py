import csv
import unicodedata
import os

def normalize_text(text):
    if not text:
        return ""
    # Normalize unicode characters (e.g. accents)
    text = unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('utf-8')
    return text.lower().strip()

def get_tokens(text):
    return [t for t in normalize_text(text).split() if t]

def load_csv(filepath):
    with open(filepath, mode='r', encoding='utf-8', errors='replace') as f:
        reader = csv.DictReader(f)
        return list(reader)

def match_people():
    listado_path = r'c:\Repositorios\filtrado encuesta\Listado de Cachurecos Atlanta csv.csv'
    survey_path = r'c:\Repositorios\filtrado encuesta\test-1-survey - Form Responses 1.csv'
    
    output_matched = r'c:\Repositorios\filtrado encuesta\matched_people.csv'
    output_ambiguous = r'c:\Repositorios\filtrado encuesta\ambiguous_matches.csv'
    output_unmatched = r'c:\Repositorios\filtrado encuesta\unmatched_people.csv'

    listado_data = load_csv(listado_path)
    survey_data = load_csv(survey_path)

    # Pre-process Listado for faster matching
    # We will store the normalized tokens for each person
    listado_processed = []
    for row in listado_data:
        n1 = normalize_text(row.get('PRIMER_NOMBRE', ''))
        n2 = normalize_text(row.get('SEGUNDO_NOMBRE', ''))
        a1 = normalize_text(row.get('PRIMER_APELLIDO', ''))
        a2 = normalize_text(row.get('SEGUNDO_APELLIDO', ''))
        
        # Create a set of tokens for checking subset
        # And keep n1 for the first-name check
        tokens = [t for t in [n1, n2, a1, a2] if t]
        
        listado_processed.append({
            'row': row,
            'n1': n1,
            'tokens_set': set(tokens),
            'tokens_list': tokens
        })

    matches = []
    ambiguous = []
    unmatched = []

    for s_row in survey_data:
        s_name = s_row.get('nombre', '')
        if not s_name:
            # If no name, cannot match
            unmatched.append(s_row)
            continue

        s_tokens = get_tokens(s_name)
        if not s_tokens:
            unmatched.append(s_row)
            continue

        candidates = []
        
        for l_item in listado_processed:
            l_n1 = l_item['n1']
            l_tokens_set = l_item['tokens_set']
            
            # Criteria 1: First token of Survey Name must match First Name of Listado
            # This is a strong heuristic. "Juan Perez" vs "Juan Antonio Perez".
            # But what if Survey is "J. Perez"? We assume full words.
            # What if Survey is "Perez Juan"? (Lastname Firstname). 
            # The user said "nombre" so usually it's "Name Surname".
            # Let's try strict first name match first.
            
            if not l_n1: 
                continue

            # Check if s_tokens[0] matches l_n1
            if s_tokens[0] != l_n1:
                continue
            
            # Criteria 2: All survey tokens must be present in Listado tokens
            # This handles "Juan Perez" in "Juan Antonio Perez Gomez"
            if all(token in l_tokens_set for token in s_tokens):
                candidates.append(l_item['row'])

        if len(candidates) == 1:
            # Unambiguous match
            combined = {**s_row, **candidates[0]}
            matches.append(combined)
        elif len(candidates) > 1:
            # Ambiguous
            # We will store the survey row and maybe a summary of candidates
            s_row['possible_matches_count'] = len(candidates)
            # Add candidate details (e.g. IDs)
            candidate_ids = [c.get('NUMERO_IDENTIDAD', 'Unknown') for c in candidates]
            s_row['candidate_ids'] = "; ".join(candidate_ids)
            # Also add names for clarity
            candidate_names = []
            for c in candidates:
                full_name = f"{c.get('PRIMER_NOMBRE','')} {c.get('SEGUNDO_NOMBRE','')} {c.get('PRIMER_APELLIDO','')} {c.get('SEGUNDO_APELLIDO','')}"
                candidate_names.append(full_name.strip())
            s_row['candidate_names'] = " | ".join(candidate_names)
            
            ambiguous.append(s_row)
        else:
            # No match found with strict criteria
            # We could try looser criteria (e.g. match on any token), but user said "sin lugar a dudas"
            unmatched.append(s_row)

    # Write outputs
    if matches:
        # Collect all headers
        fieldnames = list(matches[0].keys())
        with open(output_matched, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(matches)
    
    if ambiguous:
        fieldnames = list(ambiguous[0].keys())
        with open(output_ambiguous, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(ambiguous)

    print(f"Processing complete.")
    print(f"Matches found: {len(matches)}")
    print(f"Ambiguous cases: {len(ambiguous)}")
    print(f"Unmatched/No Name: {len(unmatched)}")
    print(f"Files created: {output_matched}, {output_ambiguous}")

if __name__ == "__main__":
    match_people()
