from transformers import pipeline
import math

class SummarizationService:
    def __init__(self):
        print("Loading BART summarization model...")
        # device=0 for GPU, -1 for CPU. Automatic detection usually works with pipeline if device is specified,
        # but let's stick to CPU safe default or let transformers handle it.
        # To force GPU if available: device=0
        self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

    def summarize(self, text: str, max_length: int = 150, min_length: int = 50) -> str:
        """
        Summarizes the given text. Handles long text by chunking.
        """
        # Simple heuristic chunking. BART token limit is 1024.
        # We'll roughly estimate words -> tokens. 1 word ~ 1.3 tokens.
        # Let's chunk safely at around 3000 chars or 600 words.
        
        chunks = self._chunk_text(text)
        summaries = []
        
        for chunk in chunks:
            # summarize each chunk
            # Adjust max_length for chunks to avoid errors if chunk is small
            chunk_len = len(chunk.split())
            if chunk_len < 30:
                summaries.append(chunk) # Too short to summarize, just keep it
                continue
                
            try:
                # Dynamic max_length based on input
                dynamic_max = min(max_length, int(chunk_len * 0.6))
                dynamic_min = min(min_length, int(chunk_len * 0.2))
                
                output = self.summarizer(chunk, max_length=dynamic_max, min_length=dynamic_min, do_sample=False)
                summaries.append(output[0]['summary_text'])
            except Exception as e:
                print(f"Error summarizing chunk: {e}")
                summaries.append(chunk)

        final_summary = " ".join(summaries)
        return final_summary

    def _chunk_text(self, text: str, chunk_size: int = 3000) -> list[str]:
        """
        Splits text into chunks of approximately chunk_size characters, 
        respecting sentence boundaries where possible.
        """
        if len(text) <= chunk_size:
            return [text]
            
        chunks = []
        current_chunk = ""
        
        sentences = text.split('. ')
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) < chunk_size:
                current_chunk += sentence + ". "
            else:
                chunks.append(current_chunk.strip())
                current_chunk = sentence + ". "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
            
        return chunks

# Singleton instance
summarization_service = SummarizationService()
