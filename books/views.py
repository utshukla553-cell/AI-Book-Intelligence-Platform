import google.generativeai as genai
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Book
from .serializers import BookSerializer

# --- Configuration ---
# Setting up Gemini AI (Using 1.5 Flash for faster responses)
genai.configure(api_key="AIzaSyB35ofeN8ZgC7j5Z-wLo46x2a97PpYeKgE")
model = genai.GenerativeModel('gemini-1.5-flash')

# --- Frontend Views ---

def book_search(request):
    """
    Handles the main search page. 
    Searches books in DB and fetches AI insights via Gemini.
    """
    query = request.GET.get('q', '')
    results = Book.objects.filter(title__icontains=query) if query else []
    ai_response = ""

    if query and results.exists():
        # Context building for RAG: taking titles of top 5 matches
        context_books = ", ".join([book.title for book in results[:5]])
        
        # Professional Prompt for dual insight: Summary + Genre
        prompt = (
            f"User searched for '{query}'. Based on these books: {context_books}, "
            "provide a 2-line summary in Hinglish and predict the most likely Genre."
        )
        
        try:
            response = model.generate_content(prompt)
            ai_response = response.text
        except Exception as e:
            ai_response = "AI Insight is currently unavailable. Please try again later."

    return render(request, 'books/search.html', {
        'results': results, 
        'query': query, 
        'ai_response': ai_response
    })

# --- REST API Endpoints (DRF) ---

@api_view(['GET'])
def api_book_list(request):
    """
    API to list all books. Fulfills the 'GET List' requirement.
    """
    books = Book.objects.all()
    serializer = BookSerializer(books, many=True)
    return Response(serializer.data)

@api_view(['POST'])
def api_rag_query(request):
    """
    Endpoint for RAG-based Q&A.
    """
    user_query = request.data.get('query')
    if not user_query:
        return Response({"error": "Query parameter is required"}, status=400)
    
    # Simple semantic-ish search using titles
    db_results = Book.objects.filter(title__icontains=user_query)[:5]
    context = ", ".join([b.title for b in db_results])
    
    prompt = f"Using the following context: {context}, answer the user: {user_query}"
    
    try:
        response = model.generate_content(prompt)
        return Response({
            "answer": response.text, 
            "sources": [b.title for b in db_results]
        })
    except Exception as e:
        return Response({"error": "AI service failure"}, status=500)