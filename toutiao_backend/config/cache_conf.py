import json
from typing import Any

import redis.asyncio as redis

#创建Redis的连接对象
redis_client = redis.Redis(
    host="localhost", #Redis服务器的主机地址
    port=6379, #Redis端口号
    db=0, #Redis数据库编号，0-15
    decode_responses=True, #是否将字节数据自动解码为字符串
    password="123456" #数据库密码
)

#设置和读取（字符串 和 列表或字典）“[{}]”

#读字符串
async def get_cache(key):
    # return await redis_client.get(key)
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败：{e}")
        return None
#读取：列表或字典
async def get_json_cache(key):
    try:
        data =  await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取JSON缓存失败：{e}")
        return None

#设置缓存 setex(key, expire, value)
async def set_cache(key: str, value: Any, expire: int = 3600):
    try:
        if isinstance(value, (dict, list)):
            #转字符串再存
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        print(f"设置缓存失败：{e}")
        return False