# netlify/functions/search.py
import json
import os
from whoosh.index import open_dir
from whoosh.qparser import QueryParser
import re

def handler(event, context):
    """
    This is the main function that Netlify will run.
    It receives the search query from the browser.
    """
    
    # Get the search query from the URL (e.g., .../search?q=myterm)
    query_str = event.get('queryStringParameters', {}).get('q', '').strip()

    if not query_str:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Search query is missing.'})
        }

    try:
        # The index is deployed alongside the function. We need to find its path.
        current_dir = os.path.dirname(os.path.abspath(__file__))
        index_path = os.path.join(current_dir, "pdf_index")
        
        ix = open_dir(index_path)
        parser = QueryParser("content", schema=ix.schema)
        
        # Add wildcards for partial word search
        terms = query_str.split()
        wildcard_query_str = " ".join([term + "*" for term in terms])
        query = parser.parse(wildcard_query_str)
        
        search_results = []
        with ix.searcher() as searcher:
            results = searcher.search(query, limit=100, sortedby="page_number")
            
            for hit in results:
                snippet_with_tags = hit.highlights("content", top=1)
                cleaned_snippet = re.sub(r'<.*?>', '', snippet_with_tags)
                final_snippet = ' '.join(cleaned_snippet.split())
                
                search_results.append({
                    'page_number': hit['page_number'],
                    'snippet': final_snippet
                })

        return {
            'statusCode': 200,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(search_results)
        }

    except Exception as e:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': str(e)})
        }