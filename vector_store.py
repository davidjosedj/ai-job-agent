import chromadb
from chromadb.config import Settings
import uuid

class VectorStore:
    """ChromaDB vector store for semantic job search using RAG"""
    
    def __init__(self, persist_directory="./chroma_db"):
        """Initialize ChromaDB with persistent storage"""
        self.client = chromadb.Client(Settings(
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="job_listings",
            metadata={"description": "Job listings with embeddings for semantic search"}
        )
        print(f"Vector store initialized. Current jobs: {self.collection.count()}")
    
    def add_jobs(self, jobs, embeddings):
        """
        Add jobs with their embeddings to vector store
        
        Args:
            jobs: List of job dictionaries
            embeddings: Numpy array of embeddings
        """
        if len(jobs) == 0:
            return
        
        # Prepare data for ChromaDB
        ids = [str(uuid.uuid4()) for _ in jobs]
        documents = [
            f"{job['title']} at {job['company']} in {job['location']}"
            for job in jobs
        ]
        metadatas = [
            {
                "title": job['title'],
                "company": job['company'],
                "location": job['location'],
                "source": job['source'],
                "url": job['url'],
                "description": job['description'][:500]  # Truncate for metadata
            }
            for job in jobs
        ]
        
        # Add to collection
        self.collection.add(
            ids=ids,
            embeddings=embeddings.tolist(),
            documents=documents,
            metadatas=metadatas
        )
        
        print(f"Added {len(jobs)} jobs to vector store")
    
    def search_similar_jobs(self, query_embedding, top_k=20):
        """
        Semantic search: Find most similar jobs using vector similarity
        
        Args:
            query_embedding: User profile embedding
            top_k: Number of results to return
            
        Returns:
            List of similar jobs with similarity scores
        """
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, self.collection.count())
        )
        
        # Convert results to job format
        similar_jobs = []
        
        if results['metadatas'] and len(results['metadatas'][0]) > 0:
            for i, metadata in enumerate(results['metadatas'][0]):
                job = {
                    'title': metadata['title'],
                    'company': metadata['company'],
                    'location': metadata['location'],
                    'source': metadata['source'],
                    'url': metadata['url'],
                    'description': metadata['description'],
                    'similarity_score': 1 - results['distances'][0][i]  # Convert distance to similarity
                }
                similar_jobs.append(job)
        
        return similar_jobs
    
    def clear(self):
        """Clear all jobs from vector store"""
        self.client.delete_collection("job_listings")
        self.collection = self.client.get_or_create_collection(
            name="job_listings",
            metadata={"description": "Job listings with embeddings for semantic search"}
        )
        print("Vector store cleared")
    
    def get_count(self):
        """Get total number of jobs in vector store"""
        return self.collection.count()
