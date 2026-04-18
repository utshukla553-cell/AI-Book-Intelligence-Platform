from rest_framework import serializers
from .models import Book

class BookSerializer(serializers.ModelSerializer):
    """
    Serializer to convert Book model instances into JSON for the API.
    """
    class Meta:
        model = Book
        fields = ['id', 'title', 'author', 'rating', 'description', 'book_url']