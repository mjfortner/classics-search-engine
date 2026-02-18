from pydantic import BaseModel
from typing import Optional
from enum import Enum


class Language(str, Enum):
    GREEK = "greek"
    LATIN = "latin"


class Passage(BaseModel):
    original: str
    translation: str
    citation: str
    language: Language


class SearchResult(BaseModel):
    passage: Passage
    relevance_score: float
    themes: list[str]


class QueryInterpretation(BaseModel):
    author: Optional[str] = None
    work: Optional[str] = None
    themes: Optional[list[str]] = None
    characters: Optional[list[str]] = None
    book: Optional[str] = None
    section: Optional[str] = None


class SearchRequest(BaseModel):
    query: str


class SearchResponse(BaseModel):
    results: list[SearchResult]
    query_interpretation: Optional[QueryInterpretation] = None


class WorkInfo(BaseModel):
    id: str
    author: str
    title: str
    language: Language
    description: Optional[str] = None


class WorksResponse(BaseModel):
    works: list[WorkInfo]


class PassageRequest(BaseModel):
    urn: str


class TextPassage(BaseModel):
    id: int
    author: str
    work: str
    book: Optional[str]
    section: Optional[str]
    original_text: str
    translation: str
    language: Language
    themes: list[str]
    characters: list[str]
    embedding: Optional[list[float]] = None
