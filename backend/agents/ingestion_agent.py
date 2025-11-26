from lib.parse_docs import parse_document
from lib.vector_db import add_documents
import os

class IngestionAgent:
    async def process_file(self, file_path: str):
        """Process a single file and add to vector database"""
        try:
            parsed = await parse_document(file_path)
            chunk_count = await add_documents(parsed["chunks"], parsed["filename"])
            
            return {
                "success": True,
                "chunks": chunk_count,
                "filename": parsed["filename"]
            }
        except Exception as error:
            print(f"IngestionAgent error: {error}")
            raise error
    
    async def process_multiple_files(self, file_paths: list):
        """Process multiple files"""
        import asyncio
        
        # Process files sequentially to avoid issues
        # (Can be changed to parallel processing later if needed)
        results = []
        for file_path in file_paths:
            try:
                result = await self.process_file(file_path)
                results.append(result)
            except Exception as error:
                print(f"Error processing {file_path}: {error}")
                results.append({
                    "success": False,
                    "chunks": 0,
                    "filename": os.path.basename(file_path),
                    "error": str(error)
                })
        
        return results

