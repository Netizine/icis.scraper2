from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
import json


@dataclass
class Thumbnail:
    url: Optional[str]
    caption: Optional[str]
    typename: str = "Thumbnail"


@dataclass
class Article:
    id: str
    headline: str
    isBookmarked: bool
    snippet: str
    publishedOn: int  # milliseconds timestamp
    thumbnail: Thumbnail
    typename: str = "ArticleSummary"

    @property
    def published_datetime(self) -> datetime:
        """Convert millisecond timestamp to datetime object"""
        return datetime.fromtimestamp(self.publishedOn / 1000)


@dataclass
class PageInfo:
    hasNextPage: bool
    endCursor: str
    typename: str = "PageInfoType"


@dataclass
class NewsStreamArticles:
    articles: List[Article]
    pageInfo: PageInfo
    typename: str = "NewsStreamArticles"


@dataclass
class News:
    newsStreamArticles: NewsStreamArticles
    typename: str = "News"


@dataclass
class NewsResponse:
    data: dict
    
    def __post_init__(self):
        # Debug print
        print("Received data structure:")
        print(json.dumps(self.data, indent=2))
        
        if not isinstance(self.data, dict):
            raise ValueError(f"Expected dict, got {type(self.data)}")
            
        if 'data' not in self.data:
            raise KeyError(f"Missing 'data' key in response. Keys found: {list(self.data.keys())}")
            
        # The actual data is nested inside a 'data' key in the GraphQL response
        graphql_data = self.data['data']
        
        if 'news' not in graphql_data:
            raise KeyError(f"Missing 'news' key in data. Keys found: {list(graphql_data.keys())}")
        news_data = graphql_data["news"]
        articles_data = news_data["newsStreamArticles"]
        
        # Convert raw article data to Article objects
        articles = [
            Article(
                id=art["id"],
                headline=art["headline"],
                isBookmarked=art["isBookmarked"],
                snippet=art["snippet"],
                publishedOn=art["publishedOn"],
                thumbnail=Thumbnail(
                    url=art["thumbnail"]["url"],
                    caption=art["thumbnail"]["caption"]
                )
            )
            for art in articles_data["articles"]
        ]
        
        # Create page info object
        page_info = PageInfo(
            hasNextPage=articles_data["pageInfo"]["hasNextPage"],
            endCursor=articles_data["pageInfo"]["endCursor"]
        )
        
        # Create news stream articles object
        news_stream = NewsStreamArticles(
            articles=articles,
            pageInfo=page_info
        )
        
        # Create news object
        self.news = News(newsStreamArticles=news_stream)
    
    @property
    def articles(self) -> List[Article]:
        """Convenience property to get articles directly"""
        return self.news.newsStreamArticles.articles
    
    @property
    def has_next_page(self) -> bool:
        """Convenience property to check if there are more articles"""
        return self.news.newsStreamArticles.pageInfo.hasNextPage
    
    @property
    def next_cursor(self) -> str:
        """Convenience property to get the next page cursor"""
        return self.news.newsStreamArticles.pageInfo.endCursor
