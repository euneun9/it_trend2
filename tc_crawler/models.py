from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class ListItem:
	title: str
	url: str
	category: Optional[str]
	authors: List[str] = field(default_factory=list)
	published_at: Optional[datetime] = None
	image_url: Optional[str] = None
	excerpt: Optional[str] = None


@dataclass
class Article:
	url: str
	title: Optional[str]
	content_text: str
	html: Optional[str] = None
	language: Optional[str] = None


@dataclass
class Translated:
	provider: str
	summary_ko: Optional[str]
	full_ko: Optional[str]


@dataclass
class Analyzed:
	keywords: List[str]
	keyword_scores: List[float]
