from sentence_transformers import SentenceTransformer
import numpy as np

class JobEmbedder:
    """Converts job descriptions to vector embeddings for semantic search"""
    
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        """
        Initialize embedding model
        all-MiniLM-L6-v2: Fast, lightweight, 384 dimensions
        """
        print(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print("Embedding model loaded successfully")
    
    def embed_job(self, job):
        """
        Convert job to embedding vector
        Combines title, company, location, and description for rich semantic representation
        """
        # Create rich text representation
        text = f"{job['title']} at {job['company']} in {job['location']}. {job['description']}"
        
        # Generate embedding
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def embed_profile(self, profile):
        """
        Convert user profile to embedding vector for similarity search
        """
        # Create profile text
        text = f"""
        Looking for {', '.join(profile['preferred_roles'])} roles.
        Skills: {', '.join(profile['skills'])}.
        Experience: {profile['experience_years']} years.
        Preferred locations: {', '.join(profile['preferred_locations'])}.
        """
        
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def embed_batch(self, jobs):
        """Embed multiple jobs at once (faster)"""
        texts = [
            f"{job['title']} at {job['company']} in {job['location']}. {job['description']}"
            for job in jobs
        ]
        embeddings = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=True)
        return embeddings
