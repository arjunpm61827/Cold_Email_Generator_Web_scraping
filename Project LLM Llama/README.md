# Automated Job Scraper & Portfolio Matcher

This project demonstrates how to:
- Scrape a job posting from the web
- Extract structured job information using LLMs (LangChain + Groq)
- Match job requirements to your portfolio using ChromaDB
- Generate a tailored cold email using LLMs

## Features

- **Web Scraping:** Automatically fetches job descriptions from a given URL.
- **LLM Extraction:** Uses a language model to extract structured job data (role, experience, skills, description).
- **Portfolio Matching:** Compares job requirements to your own portfolio stored in a ChromaDB vector database.
- **Automated Email Generation:** Crafts a cold email tailored to the job and your portfolio.

## Requirements

- Python 3.8+
- Jupyter Notebook
- `langchain`, `chromadb`, `pandas`
- A Groq API key

## Usage

1. Clone this repository.
2. Place your portfolio data in `my_portfolio.csv`.
3. Open `Project1.ipynb` in Jupyter.
4. Replace `'YOUR_GROQ_API_KEY'` in the notebook with your actual key.
5. Run the notebook cells in order.

## File Structure

- `Project1.ipynb` — Main notebook with all steps and code.
- `my_portfolio.csv` — Your portfolio data (CSV format).
- `vectorstore/` — ChromaDB persistent storage.

## Example Portfolio CSV

| Techstack         | Links                |
|-------------------|---------------------|
| Python, MySQL     | https://your.link/1 |
| JavaScript, React | https://your.link/2 |

## License

MIT
