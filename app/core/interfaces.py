from abc import ABC, abstractmethod
from typing import TypeVar, Generic

T = TypeVar("T")
CreateDTO = TypeVar("CreateDTO")
UpdateDTO = TypeVar("UpdateDTO")


class IRepository(ABC, Generic[T]):
    @abstractmethod
    async def get_by_id(self, id: int) -> T | None:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        pass

    @abstractmethod
    async def create(self, obj_data: dict) -> T:
        pass

    @abstractmethod
    async def update(self, id: int, obj_data: dict) -> T | None:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass


class IService(ABC, Generic[T, CreateDTO, UpdateDTO]):
    @abstractmethod
    async def get(self, id: int) -> T:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        pass

    @abstractmethod
    async def create(self, data: CreateDTO) -> T:
        pass

    @abstractmethod
    async def update(self, id: int, data: UpdateDTO) -> T:
        pass

    @abstractmethod
    async def delete(self, id: int) -> bool:
        pass
