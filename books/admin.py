from django.contrib import admin

from .models import Author, Book, BookCopy, Category


class BookCopyInline(admin.TabularInline):
    model = BookCopy
    extra = 1


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'isbn', 'publisher']
    search_fields = ['title', 'isbn']
    filter_horizontal = ['authors', 'categories']
    inlines = [BookCopyInline]


admin.site.register(Author)
admin.site.register(Category)
admin.site.register(BookCopy)