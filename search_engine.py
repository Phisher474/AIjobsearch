import json
import re

class SearchEngine:
    def __init__(self, data_path):
        self.jobs = []
        self.load_data(data_path)
        
    def load_data(self, data_path):
        print(f"Loading jobs from {data_path}...")
        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        self.jobs.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
            print(f"Loaded {len(self.jobs)} jobs.")
        except Exception as e:
            print(f"Error loading data: {e}")

    def normalize_text(self, text):
        if not text:
            return ""
        text = text.lower()
        text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
        return " ".join(text.split())

    def extract_location(self, query):
        """
        Detects common location entities in the query.
        """
        query_norm = self.normalize_text(query)
        # Expansion of common locations
        locations = {
            'new york': ['new york', 'nyc', 'ny', 'manhattan'],
            'chicago': ['chicago', 'il'],
            'san francisco': ['san francisco', 'sf', 'bay area'],
            'remote': ['remote', 'work from home'],
            'california': ['california', 'ca'],
            'texas': ['texas', 'tx'],
            'florida': ['florida', 'fl'],
            'pakistan': ['pakistan', 'islamabad', 'lahore', 'karachi', 'pk'],
            'india': ['india', 'bangalore', 'mumbai', 'delhi'],
            'uk': ['uk', 'united kingdom', 'london', 'manchester'],
            'germany': ['germany', 'berlin', 'munich']
        }
        
        found = []
        for loc, synonyms in locations.items():
            if any(s in query_norm for s in synonyms):
                found.append(loc)
        return found

    def search(self, query):
        """
        High-precision search with query deconstruction.
        """
        if not query:
            return self.jobs
            
        query_norm = self.normalize_text(query)
        keywords = query_norm.split()
        
        # High-precision: Extract constraints
        locations = self.extract_location(query)
        
        # Mandatory keywords (e.g., if "software" is in query, it MUST be in title or category)
        mandatory = []
        if 'software' in keywords: mandatory.append('software')
        if 'engineer' in keywords: mandatory.append('engineer')
        if 'developer' in keywords: mandatory.append('developer')
        if 'manager' in keywords: mandatory.append('manager')
        if 'intern' in keywords: mandatory.append('intern')
        if 'senior' in keywords: mandatory.append('senior')

        scored_results = []
        
        for job in self.jobs:
            v5 = job.get('v5_processed_job_data', {})
            title = self.normalize_text(v5.get('core_job_title', ''))
            category = self.normalize_text(v5.get('job_category', ''))
            location_text = self.normalize_text(v5.get('formatted_workplace_location', ''))
            workplace_type = str(v5.get('workplace_type', '')).lower()
            summary = self.normalize_text(v5.get('requirements_summary', ''))
            
            # 1. Mandatory Filter
            if mandatory:
                content_for_mandatory = title + " " + category
                if not all(m in content_for_mandatory for m in mandatory):
                    continue
            
            # 2. Location Filter (Strict if location is in query)
            if locations:
                match_any_loc = False
                for loc in locations:
                    if loc == 'remote' and workplace_type == 'remote':
                        match_any_loc = True
                    elif loc in location_text:
                        match_any_loc = True
                if not match_any_loc:
                    continue

            # 3. Scoring
            score = 0
            
            # Exact title match (huge boost)
            if query_norm in title:
                score += 100
            
            # Keyword matches
            for k in keywords:
                if k in title:
                    score += 20
                if k in category:
                    score += 10
                if k in summary:
                    score += 2
                    
            if score > 0 or not keywords: # Add if no keywords but passed filters
                scored_results.append((score, job))
                
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return [job for score, job in scored_results]

    def refine(self, current_results, user_instruction):
        """
        Maintains high precision during refinement.
        """
        instruction = self.normalize_text(user_instruction)
        refined = []
        
        is_remote = "remote" in instruction
        is_onsite = "onsite" in instruction or "on site" in instruction
        
        # Location detection in instruction
        locs = self.extract_location(user_instruction)

        for job in current_results:
            v5 = job.get('v5_processed_job_data', {})
            
            w_type = str(v5.get('workplace_type', '')).lower()
            if is_remote and w_type != 'remote':
                continue
            if is_onsite and w_type != 'onsite':
                continue
                
            if locs and "remote" not in locs:
                loc_txt = self.normalize_text(v5.get('formatted_workplace_location', ''))
                if not any(loc in loc_txt for loc in locs):
                    continue
            
            refined.append(job)
            
        return refined

if __name__ == "__main__":
    engine = SearchEngine('jobs.jsonl')
    test_query = "Senior software engineer in new york"
    results = engine.search(test_query)
    print(f"Query: '{test_query}' -> Found: {len(results)}")
    
    for i, job in enumerate(results[:5]):
        v5 = job.get('v5_processed_job_data', {})
        print(f"{i+1}. {v5.get('core_job_title')} in {v5.get('formatted_workplace_location')}")
