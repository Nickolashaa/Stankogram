from typing import NotRequired, Sequence, TypedDict


class UniversityGroupGetListFilters(TypedDict):
    ids: NotRequired[Sequence[int]]
    search_query: NotRequired[str]
