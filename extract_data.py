import pypdf
import pandas as pd
import re
import os

# Define constants
CATEGORIES = {'OC', 'BCA', 'BCB', 'BCC', 'BCD', 'BCE', 'SC', 'ST', 'SC1', 'SC2', 'SC3', 'ST1', 'ST2', 'ST3'}
GENDERS = {'M', 'F'}

merit_list_path = r"final merit list.pdf"
allotment_path = r"collegewise allotment.pdf"

def clean_college_name(name):
    return re.sub(r'\s+', ' ', name).strip()

def clean_name(name):
    return re.sub(r'\s+', ' ', name).strip()

def is_float(val):
    try:
        float(val)
        return True
    except ValueError:
        return False

def parse_merit_list():
    print("Parsing Final Merit List PDF...")
    if not os.path.exists(merit_list_path):
        print(f"Error: {merit_list_path} not found!")
        return []
        
    reader = pypdf.PdfReader(merit_list_path)
    total_pages = len(reader.pages)
    print(f"Total pages in Merit List: {total_pages}")
    
    bca_records = []
    last_sno = 0
    
    for page_idx in range(total_pages):
        if page_idx % 50 == 0:
            print(f"  Processing page {page_idx}/{total_pages}...")
            
        page = reader.pages[page_idx]
        text = page.extract_text()
        if not text:
            continue
            
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            tokens = line.split()
            if not tokens:
                continue
                
            sno = None
            roll = None
            rank = None
            score_tokens_start_idx = -1
            
            # Case A: S.No is separate (tokens[0]) and Roll+Rank is merged (tokens[1])
            if tokens[0].isdigit() and len(tokens) >= 5:
                if len(tokens[1]) >= 11 and tokens[1].isdigit():
                    sno = int(tokens[0])
                    roll = tokens[1][:10]
                    rank = int(tokens[1][10:])
                    score_tokens_start_idx = 2
                elif len(tokens[1]) == 10 and tokens[1].isdigit() and tokens[2].isdigit():
                    sno = int(tokens[0])
                    roll = tokens[1]
                    rank = int(tokens[2])
                    score_tokens_start_idx = 3
                    
            # Case B: S.No + Roll + Rank are all merged in tokens[0]
            if sno is None and len(tokens[0]) >= 12 and tokens[0].isdigit():
                found = False
                for p in range(1, 6):
                    if p >= len(tokens[0]):
                        break
                    sno_cand = int(tokens[0][:p])
                    
                    # Strict S.No monotonicity constraint to avoid false small splits
                    if last_sno == 0:
                        condition = (sno_cand in {1, 2})
                    else:
                        condition = (sno_cand > last_sno and (sno_cand - last_sno) <= 5)
                        
                    if condition:
                        sno = sno_cand
                        roll = tokens[0][p : p + 10]
                        rank_str = tokens[0][p + 10 :]
                        if rank_str.isdigit():
                            rank = int(rank_str)
                            score_tokens_start_idx = 1
                            found = True
                            break
                            
                # Fallback matching 10-digit roll number starting with 12 or 42
                if not found:
                    match = re.search(r'(12|42)\d{8}', tokens[0])
                    if match:
                        start_idx = match.start()
                        sno_str = tokens[0][:start_idx]
                        roll_cand = match.group(0)
                        rank_str = tokens[0][start_idx + 10 :]
                        if sno_str.isdigit() and rank_str.isdigit():
                            sno = int(sno_str)
                            roll = roll_cand
                            rank = int(rank_str)
                            score_tokens_start_idx = 1
                            found = True

            if sno is None or score_tokens_start_idx == -1:
                continue
                
            last_sno = sno
            
            # Extract Scores and Details dynamically
            scores = []
            details_start_idx = score_tokens_start_idx
            for idx in range(score_tokens_start_idx, len(tokens)):
                if is_float(tokens[idx]):
                    scores.append(tokens[idx])
                    details_start_idx = idx + 1
                else:
                    break
                    
            if not scores:
                continue
                
            score = int(float(scores[0]))
            final_score = int(float(scores[-1]))
            details = tokens[details_start_idx:]
            
            # Find the gender and category in details
            gender_idx = -1
            for i in range(len(details) - 1):
                if details[i] in GENDERS and details[i+1] in CATEGORIES:
                    gender_idx = i
                    break
                    
            if gender_idx == -1:
                continue
                
            name = clean_name(" ".join(details[:gender_idx]))
            gender = details[gender_idx]
            category = details[gender_idx + 1]
            
            # We are interested in BC-A category only
            if category != 'BCA':
                continue
                
            # Extra fields like EWS, Minority
            extra = details[gender_idx + 2:]
            ews = "NO"
            minority = "NONE"
            for token in extra:
                if token == "YES":
                    ews = "YES"
                elif token == "MSM":
                    minority = "MSM"
                elif len(token) >= 3 and token.isalpha():
                    minority = token
                    
            bca_records.append({
                "S.No": sno,
                "Roll Number": roll,
                "State Merit Rank": rank,
                "Score": score,
                "Final Score": final_score,
                "Name": name,
                "Gender": gender,
                "Category": category,
                "EWS": ews,
                "Minority": minority
            })
            
    print(f"Successfully extracted {len(bca_records)} BCA candidates from Merit List.")
    return bca_records

def parse_allotments():
    print("Parsing College-wise Allotment PDF...")
    if not os.path.exists(allotment_path):
        print(f"Error: {allotment_path} not found!")
        return []
        
    reader = pypdf.PdfReader(allotment_path)
    total_pages = len(reader.pages)
    print(f"Total pages in Allotments: {total_pages}")
    
    allot_records = []
    current_college = "UNKNOWN COLLEGE"
    current_course = "MBBS"
    
    college_re = re.compile(r'COLL\s*::\s*(.+)')
    course_re = re.compile(r'CRS\s*::\s*(.+)')
    
    for page_idx in range(total_pages):
        if page_idx % 20 == 0:
            print(f"  Processing page {page_idx}/{total_pages}...")
            
        page = reader.pages[page_idx]
        text = page.extract_text()
        if not text:
            continue
            
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            
            # Check for college definition
            college_match = college_re.match(line)
            if college_match:
                current_college = clean_college_name(college_match.group(1))
                continue
                
            # Check for course definition
            course_match = course_re.match(line)
            if course_match:
                course_str = course_match.group(1)
                if "BDS" in course_str:
                    current_course = "BDS"
                else:
                    current_course = "MBBS"
                continue
                
            tokens = line.split()
            if not tokens or not tokens[0].isdigit():
                continue
                
            if len(tokens) < 6:
                continue
                
            rank_str = tokens[0]
            roll_str = tokens[1]
            if not rank_str.isdigit() or not roll_str.isdigit() or len(roll_str) != 10:
                continue
                
            rank = int(rank_str)
            roll = roll_str
            adm_details = tokens[-1]
            middle_tokens = tokens[2:-1]
            
            # Find category and gender
            cat_idx = -1
            for i in range(len(middle_tokens) - 1):
                if middle_tokens[i] in CATEGORIES and middle_tokens[i+1] in GENDERS:
                    cat_idx = i
                    break
                    
            if cat_idx == -1:
                continue
                
            name = clean_name(" ".join(middle_tokens[:cat_idx]))
            category = middle_tokens[cat_idx]
            gender = middle_tokens[cat_idx + 1]
            
            # We check if candidate is BCA AND allotted quota is BCA (only pure BC-A quota seats)
            is_bca_cand = (category == 'BCA')
            is_bca_seat = 'BCA' in adm_details
            
            if not (is_bca_cand and is_bca_seat):
                continue
                
            # Determine EWS status
            extra = middle_tokens[cat_idx + 2:]
            ews = "NO"
            for token in extra:
                if token == "YES":
                    ews = "YES"
                    
            # Extract seat quota category
            quota_match = re.split(r'-', adm_details)
            if len(quota_match) >= 2:
                allotted_quota = "-".join(quota_match[:2])
            else:
                allotted_quota = adm_details
                
            allot_records.append({
                "College": current_college,
                "Course": current_course,
                "NEET Rank": rank,
                "Roll Number": roll,
                "Name": name,
                "Candidate Category": category,
                "Gender": gender,
                "EWS": ews,
                "Admission Details": adm_details,
                "Allotted Quota": allotted_quota
            })
            
    print(f"Successfully extracted {len(allot_records)} BCA category allotments.")
    return allot_records

def main():
    # Parse merit list
    merit_records = parse_merit_list()
    if merit_records:
        df_merit = pd.DataFrame(merit_records)
        df_merit.to_csv("bca_merit_list.csv", index=False)
        print("Saved bca_merit_list.csv")
    else:
        print("No merit list records found or parsed.")
        
    # Parse allotments
    allot_records = parse_allotments()
    if allot_records:
        df_allot = pd.DataFrame(allot_records)
        
        # Merge rank and marks from merit list if possible
        if merit_records:
            df_merit_subset = df_merit[["Roll Number", "State Merit Rank", "Score", "Final Score"]].drop_duplicates()
            df_allot = pd.merge(df_allot, df_merit_subset, on="Roll Number", how="left")
            print("Merged State Merit Rank and marks from Merit List into Allotments.")
            
        df_allot.to_csv("bca_allotments.csv", index=False)
        print("Saved bca_allotments.csv")
    else:
        print("No allotment records found or parsed.")
        
    print("\n--- Data Pre-processing Complete ---")

if __name__ == "__main__":
    main()
