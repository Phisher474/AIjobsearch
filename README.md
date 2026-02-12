# AI Job Search Engine

A high-precision job discovery platform that leverages natural language processing to match candidates with their ideal roles.

## Features
- **Semantic Search**: Understands complex user intent beyond simple keyword matching.
- **Conversational Refinement**: Iteratively narrow down results using follow-up instructions (e.g., "only remote", "above 100k").
- **Regional Intelligence**: Specialized support for global markets including Pakistan, India, UK, and Germany.
- **Direct Application**: Integrated links to job boards for immediate candidate action.

## Quick Start

### Prerequisites
- Python 3.8 or higher.
- A modern web browser.

### Installation & Run
1. **Clone or Extract** the repository to your local machine.
2. **Setup Data**: If the dataset is not present, run the following to fetch the latest sample:
   ```bash
   python download_data.py
   ```
3. **Launch the Demo**:
   ```bash
   python demo.py
   ```
   This will start the backend server and automatically open the search interface in your default browser.

## Project Structure
- `demo.py`: Simplied entry point for running the application.
- `server.py`: HTTP server handling API requests for search and refinement.
- `search_engine.py`: Core logic for keyword extraction, location detection, and job scoring.
- `index.html`: Clean, modern frontend built with vanilla HTML/CSS and JavaScript.
- `jobs.jsonl`: The job dataset (5,000 high-precision entries).
- `TOKENS_REPORT.md`: Analysis of dataset token usage and processing costs.

## Technical Details
The search engine utilizes a high-precision filter layer before scoring. It extracts mandatory constraints (like "Senior", "Software", "Remote") and enforces them strictly to ensure high relevance in search results. Location detection is handled through an expanded synonym map covering multiple international territories.
