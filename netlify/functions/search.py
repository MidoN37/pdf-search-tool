# netlify/functions/search.py
import json

def handler(event, context):
    """
    A simple test function that always returns a successful result.
    """
    # Get the search query from the URL, just to show it's being received.
    query_str = event.get('queryStringParameters', {}).get('q', 'nothing')

    # Create a fake search result.
    fake_results = [
        {
            'page_number': 123,
            'snippet': f"This is a test result for your query: '{query_str}'"
        },
        {
            'page_number': 456,
            'snippet': "If you see this, the function deployment is working!"
        }
    ]

    return {
        'statusCode': 200,
        'headers': {'Content-Type': 'application/json'},
        'body': json.dumps(fake_results)
    }
