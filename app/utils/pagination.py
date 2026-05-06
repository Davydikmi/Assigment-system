"""Pagination utilities for list views"""
from typing import List, TypeVar, Generic, Dict, Any
from math import ceil

T = TypeVar('T')


class Paginator(Generic[T]):
    """Helper for pagination"""
    
    def __init__(self, items: List[T], page: int = 1, items_per_page: int = 10):
        self.items = items
        self.page = max(1, page)
        self.items_per_page = items_per_page
        self.total_items = len(items)
        self.total_pages = ceil(self.total_items / self.items_per_page) if self.total_items > 0 else 1
        
        # Validate page number
        if self.page > self.total_pages:
            self.page = self.total_pages
    
    def get_page_items(self) -> List[T]:
        """Get items for current page"""
        start_idx = (self.page - 1) * self.items_per_page
        end_idx = start_idx + self.items_per_page
        return self.items[start_idx:end_idx]
    
    def has_previous(self) -> bool:
        """Check if previous page exists"""
        return self.page > 1
    
    def has_next(self) -> bool:
        """Check if next page exists"""
        return self.page < self.total_pages
    
    def get_previous_page(self) -> int:
        """Get previous page number"""
        return self.page - 1 if self.has_previous() else None
    
    def get_next_page(self) -> int:
        """Get next page number"""
        return self.page + 1 if self.has_next() else None
    
    def get_page_range(self, window: int = 5) -> List[int]:
        """Get page numbers to display in pagination controls"""
        if self.total_pages <= window:
            return list(range(1, self.total_pages + 1))
        
        half_window = window // 2
        start_page = max(1, self.page - half_window)
        end_page = min(self.total_pages, start_page + window - 1)
        
        if end_page - start_page < window - 1:
            start_page = max(1, end_page - window + 1)
        
        return list(range(start_page, end_page + 1))
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for template rendering"""
        return {
            "items": self.get_page_items(),
            "page": self.page,
            "total_pages": self.total_pages,
            "total_items": self.total_items,
            "has_previous": self.has_previous(),
            "has_next": self.has_next(),
            "previous_page": self.get_previous_page(),
            "next_page": self.get_next_page(),
            "page_range": self.get_page_range(),
        }
