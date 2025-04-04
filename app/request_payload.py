def create_query(after: str = None) -> dict:
    return {
    "operationName": "GetAllNewsStreamArticles",
    "variables": {
        "first": 10,
        "lang": "en",
        "includeSnippet": True,
        "includeThumbnail": True,
        "searchTerm": None,
        "commodityIds": [],
        "regionIds": [],
        "after": after
    },
    "query": """
    query GetAllNewsStreamArticles($first: Int, $after: String, $lang: String!, $includeSnippet: Boolean!, $includeThumbnail: Boolean!, $searchTerm: String, $from: Long, $to: Long, $commodityIds: [String!], $regionIds: [String!], $contentLanguage: String) {
        news {
            newsStreamArticles(
                first: $first
                after: $after
                lang: $lang
                searchTerm: $searchTerm
                orderBy: date
                from: $from
                to: $to
                commodityIds: $commodityIds
                regionIds: $regionIds
                contentLanguage: $contentLanguage
            ) {
                articles {
                    id
                    headline
                    isBookmarked
                    snippet @include(if: $includeSnippet)
                    publishedOn
                    thumbnail @include(if: $includeThumbnail) {
                        url
                        caption
                        __typename
                    }
                    __typename
                }
                pageInfo {
                    hasNextPage
                    endCursor
                    __typename
                }
                __typename
            }
            __typename
        }
    }
    """
}
