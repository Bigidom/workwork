def paginate_items(items: list, page: int = 0, per_page: int = 15):
    total = len(items)
    total_pages = (total + per_page - 1) // per_page  # округление вверх

    # Защита от выхода за границы
    page = max(0, min(page, total_pages - 1))

    start = page * per_page
    end = start + per_page
    page_items = items[start:end]

    return {
        "items": page_items,
        "current_page": page,
        "total_pages": total_pages,
        "has_prev": page > 0,
        "has_next": page < total_pages - 1
    }
