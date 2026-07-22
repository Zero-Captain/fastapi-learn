import json

from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, func, update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import get_categories_cache, set_categories_cache, get_news_list_cache, set_news_list_cache, \
    get_news_detail_cache, set_news_detail_cache, get_news_related_detail_cache, set_news_detail_cache_related
from models.news import Category, News
from schemas.base import NewsItem


async def get_categories(db:AsyncSession, skip: int = 0, limit: int = 100):
    #先尝试从缓存中获取数据
    cached_categories = await get_categories_cache()
    if cached_categories:
        return cached_categories
    stmt = select(Category).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories =  result.scalars().all() #此处是ORM结果
    #写入缓存
    if categories:
        categories = jsonable_encoder(categories)
        await set_categories_cache(categories)
    #返回数据
    return categories

async def get_news_list(db:AsyncSession, category_id, skip: int = 0, limit: int = 10):
    #先尝试从缓存中获取数据
    #跳过的数量skip = (页码-1) * 每页数量 -> 页码 = 跳过的数量//每页数量 + 1
    #await get_news_list_cache(分类id, 页码, 页码数量)
    page = skip // limit + 1
    cached_list = await get_news_list_cache(category_id, page, limit) #缓存数据是json， 不是ORM要转换
    if cached_list:
        #return cached_list #要的是ORM
        return [News(**item) for item in cached_list]
    #查询的是指定分类下的所有新闻
    stmt = select(News).where(News.category_id == category_id).offset(skip).limit(limit)
    result = await db.execute(stmt)
    news_list = result.scalars().all()

    #写入缓存
    if news_list:
        #先把ORM数据准换字典才能写入缓存
        #ORM转成Pydantic，再转成字典
        #by_alias=False 不适用别名，保存python风格，因为Redis数据是给后端用的
        news_data= [NewsItem.model_validate(item).model_dump(mode="json", by_alias=False) for item in news_list]
        await set_news_list_cache(category_id, page, limit, news_data)
    return news_list

async def get_news_count(db:AsyncSession, category_id: int):

    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one() #只能有一个结果，否则报错

async def get_news_detail(db:AsyncSession, news_id: int):
    # 先尝试从缓存中获取数据
    cached_detail = await get_news_detail_cache(news_id)#缓存数据是json， 不是ORM要转换
    if cached_detail:
        return News(**cached_detail)
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)
    news_detail = result.scalar_one_or_none()
    # 写入缓存
    if news_detail:
        # 先把ORM数据准换字典才能写入缓存
        # ORM转成Pydantic，再转成字典
        # by_alias=False 不适用别名，保存python风格，因为Redis数据是给后端用的
        news_detail_data = NewsItem.model_validate(news_detail).model_dump(mode="json", by_alias=False)
        await set_news_detail_cache(news_id, news_detail_data)
    return news_detail

async def increase_news_views(db:AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    #更新->检查数据库是否真的命中了数据->命中了返回True
    return result.rowcount > 0

async def get_related_news(db:AsyncSession, news_id: int, category_id: int, limit: int = 5):
    # 先尝试从缓存中获取数据
    cached_related_detail = await get_news_related_detail_cache(category_id, limit)#缓存数据是json， 不是ORM要转换
    if cached_related_detail:
        return [News(**item) for item in cached_related_detail]
    #order_by 排序->浏览量和发布时间
    stmt = select(News).where(News.category_id == category_id, News.id != news_id).order_by(News.views.desc(), News.publish_time.desc()).limit(limit)
    result = await db.execute(stmt)
    # return result.scalars().all()
    related_news = result.scalars().all()
    #写入缓存
    if related_news:
        #先把ORM数据准换字典才能写入缓存
        #ORM转成Pydantic，再转成字典
        #by_alias=False 不适用别名，保存python风格，因为Redis数据是给后端用的
        news_data= [NewsItem.model_validate(item).model_dump(mode="json", by_alias=False) for item in related_news]
        await set_news_detail_cache_related(category_id, limit, news_data)
    #列表推导式 推导出新闻的核心数据，然后再return
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publish_time": news_detail.publish_time,
        "category_id": news_detail.category_id,
        "views": news_detail.views
    } for news_detail in related_news]
