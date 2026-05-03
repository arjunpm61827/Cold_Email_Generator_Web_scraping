import pandas as pd
import chromadb
import uuid
from pathlib import Path


class Portfolio:
    def __init__(self, file_path=None):
        if file_path is None:
            # Default to resources/my_portfolio.csv from project root
            project_root = Path(__file__).parent.parent
            file_path = project_root / 'resources' / 'my_portfolio.csv'
        self.file_path = str(file_path)
        self.data = pd.read_csv(self.file_path)
        # Use vectorstore from project root
        project_root = Path(__file__).parent.parent
        vectorstore_path = str(project_root / 'vectorstore')
        self.chroma_client = chromadb.PersistentClient(vectorstore_path)
        self.collection = self.chroma_client.get_or_create_collection(name="portfolio")

    def load_portfolio(self):
        if not self.collection.count():
            for _, row in self.data.iterrows():
                self.collection.add(documents=row["Techstack"],
                                    metadatas={"links": row["Links"]},
                                    ids=[str(uuid.uuid4())])

    def query_links(self, skills):
        return self.collection.query(query_texts=skills, n_results=2).get('metadatas', [])