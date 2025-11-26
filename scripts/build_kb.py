#!/usr/bin/env python3
"""
Script to build knowledge base from assets directory
"""
import asyncio
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from agents.ingestion_agent import IngestionAgent
from lib.vector_db import initialize_collection

async def build_knowledge_base():
    try:
        print('🚀 Initializing ChromaDB collection...')
        await initialize_collection()
        
        agent = IngestionAgent()
        assets_dir = os.path.join(os.path.dirname(__file__), '..', 'assets')
        
        # Get all markdown, text, and JSON files from assets
        files = os.listdir(assets_dir)
        file_paths = [
            os.path.join(assets_dir, file)
            for file in files
            if os.path.splitext(file)[1].lower() in ['.md', '.txt', '.json', '.html']
        ]
        
        print(f'📚 Found {len(file_paths)} files to process:')
        for file_path in file_paths:
            print(f'  - {os.path.basename(file_path)}')
        
        print('\n🔄 Processing files...')
        results = await agent.process_multiple_files(file_paths)
        
        total_chunks = sum(r['chunks'] for r in results)
        success_count = sum(1 for r in results if r['success'])
        
        print('\n✅ Knowledge Base Built Successfully!')
        print(f'\n📊 Summary:')
        print(f'   Total Files: {len(results)}')
        print(f'   Successful: {success_count}')
        print(f'   Total Chunks: {total_chunks}')
        print(f'\n📄 File Details:')
        for result in results:
            status = '✅' if result['success'] else '❌'
            print(f'   {status} {result["filename"]}: {result["chunks"]} chunks')
        
        print('\n🎉 Knowledge base is ready for test case generation!')
    except Exception as error:
        print(f'❌ Error building knowledge base: {error}')
        if 'ChromaDB' in str(error):
            print('\n💡 Make sure ChromaDB is running:')
            print('   docker run -p 8000:8000 chromadb/chroma')
        sys.exit(1)

if __name__ == '__main__':
    asyncio.run(build_knowledge_base())

