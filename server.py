import http.server
import socketserver
import json
import urllib.parse
from search_engine import SearchEngine

PORT = 8000
engine = SearchEngine('jobs.jsonl')

class APIHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        
        if parsed_url.path == '/api/search':
            params = urllib.parse.parse_qs(parsed_url.query)
            query = params.get('query', [''])[0]
            
            results = engine.search(query)
            # Just send back essential data to keep it small
            compact_results = []
            for j in results[:20]: # Limit to 20 results for UI
                v5 = j.get('v5_processed_job_data', {})
                compact_results.append({
                    'id': j.get('id'),
                    'title': v5.get('core_job_title', 'Unknown Title'),
                    'company': v5.get('company_name', 'Unknown Company'),
                    'location': v5.get('formatted_workplace_location', 'N/A'),
                    'salary': f"${v5.get('yearly_max_compensation', 0):,}" if v5.get('yearly_max_compensation') else 'Competitive',
                    'type': v5.get('workplace_type', 'Onsite'),
                    'commitment': ", ".join(v5.get('commitment', [])),
                    'summary': v5.get('requirements_summary', ''),
                    'apply_url': j.get('apply_url', '#')
                })
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'results': compact_results}).encode())
            
        elif parsed_url.path == '/api/refine':
            # For simplicity in the prototype, we assume refinement is just another search 
            # or we could implement stateful refinement. Let's do a simple stateless filter.
            params = urllib.parse.parse_qs(parsed_url.query)
            query = params.get('query', [''])[0]
            instruction = params.get('instruction', [''])[0]
            
            initial_results = engine.search(query)
            refined = engine.refine(initial_results, instruction)
            
            compact_results = []
            for j in refined[:20]:
                v5 = j.get('v5_processed_job_data', {})
                compact_results.append({
                    'id': j.get('id'),
                    'title': v5.get('core_job_title', 'Unknown Title'),
                    'company': v5.get('company_name', 'Unknown Company'),
                    'location': v5.get('formatted_workplace_location', 'N/A'),
                    'salary': f"${v5.get('yearly_max_compensation', 0):,}" if v5.get('yearly_max_compensation') else 'Competitive',
                    'type': v5.get('workplace_type', 'Onsite'),
                    'commitment': ", ".join(v5.get('commitment', [])),
                    'summary': v5.get('requirements_summary', ''),
                    'apply_url': j.get('apply_url', '#')
                })
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'results': compact_results}).encode())
        else:
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

if __name__ == "__main__":
    with socketserver.TCPServer(("", PORT), APIHandler) as httpd:
        print(f"Serving at http://localhost:{PORT}")
        httpd.serve_forever()
