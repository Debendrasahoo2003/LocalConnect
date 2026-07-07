from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.repositories.base import BaseRepository


class CategoryRepository(BaseRepository):
    Model = Category

    async def get_by_slug(self, slug: str) -> Optional[Category]:
        result = await self.db.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_by_type(self, category_type: str) -> list[Category]:
        result = await self.db.execute(
            select(Category)
            .where(Category.type == category_type, Category.is_active == True)
            .order_by(Category.sort_order)
        )
        return list(result.scalars().all())

    async def get_parent_categories(
        self, category_type: str = None
    ) -> list[Category]:
        filters = [Category.parent_id.is_(None), Category.is_active == True]
        if category_type:
            filters.append(Category.type == category_type)

        result = await self.db.execute(
            select(Category)
            .where(*filters)
            .order_by(Category.sort_order)
        )
        return list(result.scalars().all())

    async def get_child_categories(
        self, parent_id: uuid.UUID
    ) -> list[Category]:
        result = await self.db.execute(
            select(Category)
            .where(
                Category.parent_id == parent_id,
                Category.is_active == True,
            )
            .order_by(Category.sort_order)
        )
        return list(result.scalars().all())

    async def get_category_tree(
        self, category_type: str = None
    ) -> list[dict]:
        type_filter = []
        if category_type:
            type_filter.append(Category.type == category_type)

        parents_filter = [
            Category.parent_id.is_(None),
            Category.is_active == True,
            *type_filter,
        ]
        result = await self.db.execute(
            select(Category)
            .where(*parents_filter)
            .order_by(Category.sort_order)
        )
        parents = list(result.scalars().all())

        tree = []
        for parent in parents:
            children_result = await self.db.execute(
                select(Category)
                .where(
                    Category.parent_id == parent.id,
                    Category.is_active == True,
                )
                .order_by(Category.sort_order)
            )
            children = list(children_result.scalars().all())
            tree.append({
                "id": parent.id,
                "name": parent.name,
                "slug": parent.slug,
                "description": parent.description,
                "icon": parent.icon,
                "sort_order": parent.sort_order,
                "type": parent.type,
                "children": [
                    {
                        "id": child.id,
                        "name": child.name,
                        "slug": child.slug,
                        "description": child.description,
                        "icon": child.icon,
                        "sort_order": child.sort_order,
                        "type": child.type,
                    }
                    for child in children
                ],
            })
        return tree
