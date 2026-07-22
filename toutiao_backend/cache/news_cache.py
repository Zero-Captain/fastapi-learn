#新闻相关的缓存方法：新闻分类的读取和写入
#key-value
from typing import List, Optional
from typing import Dict, Any

from config.cache_conf import get_json_cache, set_cache

CATEGORIES_KEY = "news:categories"
NEWS_LIST_PREFIX = "news_list"
NEWS_DETAIL_PREFIX = "news_detail"
NEWS_DETAIL_RELATED_PREFIX = "news_related_detail"

#获取新闻分类缓存
async def get_categories_cache():
    return await get_json_cache(CATEGORIES_KEY)

#写入新闻分类缓存:缓存的数据，缓存的过期时间
#分类、配置7200；列表：600；详情：1800；验证码：120 -- 数据越稳定，缓存越持久
#避免所有的key同时过期 引起缓存雪崩
async def set_categories_cache(data: List[Dict[str, Any]], expire: int = 7200):
    return await set_cache(CATEGORIES_KEY, data, expire)

#写入缓存-新闻列表 key = news_list:分类id:页码:页码数量 + 列表数据 + 过期时间
async def set_news_list_cache(category_id: Optional[int], page: int, size: int, news_list: List[Dict[str, Any]], expire: int = 1800):
    #调用封装的Redis的设置方法，存新闻列表到缓存
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{page}:{size}"
    return await set_cache(key, news_list, expire)

#读取缓存-新闻列表
async def get_news_list_cache(category_id: Optional[int], page: int, size: int):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}:{category_part}:{page}:{size}"
    return await get_json_cache(key)

#写入缓存-新闻详情
async def set_news_detail_cache(news_id: int, news_detail: List[Dict[str, Any]], expire: int = 1800):
    key = f"{NEWS_DETAIL_PREFIX}:{news_id}"
    return await set_cache(key, news_detail, expire)

#读取缓存-新闻详情
async def get_news_detail_cache(news_id: int):
    key = f"{NEWS_DETAIL_PREFIX}:{news_id}"
    return await get_json_cache(key)

#写入缓存-相关新闻详情
async def set_news_detail_cache_related(news_id: int, limit: int, news_detail: List[Dict[str, Any]], expire: int = 1800):
    key = f"{NEWS_DETAIL_RELATED_PREFIX}:{news_id}:{limit}"
    return await set_cache(key, news_detail, expire)

#读取缓存-相关新闻详情
async def get_news_related_detail_cache(news_id: int, limit: int):
    key = f"{NEWS_DETAIL_RELATED_PREFIX}:{news_id}:{limit}"
    return await get_json_cache(key)
