"""
Seed script to populate the database with initial disease data and test users.
Run with: python -m scripts.seed_data
"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.database import async_session_factory, engine, Base
from app.models import *
from app.core.security import get_password_hash


DISEASES_DATA = [
    {"name": "稻瘟病", "category": "真菌病害", "symptoms": "叶片出现梭形病斑，中央灰白色，边缘褐色，严重时叶片枯死", "affected_crops": "水稻", "prevention": "选用抗病品种，合理施肥，避免偏施氮肥", "treatment": "发病初期喷施三环唑或稻瘟灵", "severity_level": 4},
    {"name": "水稻纹枯病", "category": "真菌病害", "symptoms": "叶鞘出现水渍状椭圆形病斑，后变为灰绿色或灰褐色", "affected_crops": "水稻", "prevention": "合理密植，科学管水，增施钾肥", "treatment": "发病期使用井冈霉素或噻呋酰胺", "severity_level": 3},
    {"name": "小麦锈病", "category": "真菌病害", "symptoms": "叶片表面出现铁锈色粉状孢子堆，严重时叶片干枯", "affected_crops": "小麦", "prevention": "种植抗锈品种，适时播种", "treatment": "发病初期使用三唑酮或烯唑醇喷雾", "severity_level": 4},
    {"name": "小麦白粉病", "category": "真菌病害", "symptoms": "叶面出现白色粉状霉层，后期变为灰白色", "affected_crops": "小麦", "prevention": "合理密植，减少氮肥用量", "treatment": "使用三唑酮、腈菌唑喷雾防治", "severity_level": 3},
    {"name": "玉米大斑病", "category": "真菌病害", "symptoms": "叶片出现梭形大型病斑，灰褐色至黄褐色", "affected_crops": "玉米", "prevention": "选用抗病品种，及时清除病残体", "treatment": "发病初期喷施代森锰锌或多菌灵", "severity_level": 3},
    {"name": "玉米螟虫害", "category": "虫害", "symptoms": "幼虫蛀食茎秆，造成风折；穗部受害影响结实", "affected_crops": "玉米", "prevention": "冬季处理残株，消灭越冬幼虫", "treatment": "心叶期使用Bt制剂或辛硫磷颗粒", "severity_level": 4},
    {"name": "番茄早疫病", "category": "真菌病害", "symptoms": "叶片出现同心轮纹状黑褐色病斑，由下部叶片向上蔓延", "affected_crops": "番茄", "prevention": "与非茄科作物轮作，加强通风", "treatment": "使用百菌清或代森锰锌喷雾", "severity_level": 3},
    {"name": "番茄晚疫病", "category": "真菌病害", "symptoms": "叶片出现水渍状暗绿色病斑，湿度大时产生白色霉层", "affected_crops": "番茄", "prevention": "避免积水，控制棚室湿度", "treatment": "发病初期使用甲霜灵锰锌或烯酰吗啉", "severity_level": 5},
    {"name": "黄瓜霜霉病", "category": "真菌病害", "symptoms": "叶背面产生紫灰色或黑色霉层，叶正面出现角形淡黄色病斑", "affected_crops": "黄瓜", "prevention": "控制温湿度，加强通风", "treatment": "使用烯酰吗啉或氟吗啉喷雾", "severity_level": 4},
    {"name": "葡萄灰霉病", "category": "真菌病害", "symptoms": "果实表面产生灰色霉层，果实腐烂", "affected_crops": "葡萄", "prevention": "合理修剪，保持通风透光", "treatment": "使用腐霉利或异菌脲防治", "severity_level": 3},
    {"name": "苹果褐斑病", "category": "真菌病害", "symptoms": "叶片出现褐色不规则病斑，严重时提早落叶", "affected_crops": "苹果", "prevention": "清除落叶，加强树体管理", "treatment": "使用多抗霉素或代森锰锌喷雾", "severity_level": 3},
    {"name": "柑橘黄龙病", "category": "细菌病害", "symptoms": "叶片斑驳黄化，果实畸形着色不均，全株衰退", "affected_crops": "柑橘", "prevention": "防治柑橘木虱，使用无病苗木", "treatment": "目前无有效治疗方法，需挖除病树", "severity_level": 5},
    {"name": "蚜虫害", "category": "虫害", "symptoms": "群集在嫩叶和嫩梢上刺吸汁液，导致叶片卷缩变形", "affected_crops": "多种作物", "prevention": "保护天敌，合理使用黄板诱杀", "treatment": "使用吡虫啉或啶虫脒喷雾", "severity_level": 2},
    {"name": "红蜘蛛害", "category": "虫害", "symptoms": "叶片出现灰白色小点，严重时叶片发黄脱落", "affected_crops": "多种作物", "prevention": "保持适当湿度，保护捕食螨", "treatment": "使用阿维菌素或螺螨酯喷雾", "severity_level": 3},
]


async def seed():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        # Create test users
        users = [
            User(username="farmer_zhang", email="zhang@example.com", hashed_password=get_password_hash("123456"), role="farmer", phone="13800138001", region="山东省济南市"),
            User(username="farmer_li", email="li@example.com", hashed_password=get_password_hash("123456"), role="farmer", phone="13800138002", region="河南省郑州市"),
            User(username="expert_wang", email="wang@example.com", hashed_password=get_password_hash("123456"), role="expert", phone="13800138003", region="北京市"),
            User(username="expert_chen", email="chen@example.com", hashed_password=get_password_hash("123456"), role="expert", phone="13800138004", region="南京市"),
            User(username="admin", email="admin@example.com", hashed_password=get_password_hash("admin123"), role="admin", phone="13800138000", region="北京市"),
        ]
        for u in users:
            session.add(u)

        # Create diseases
        for d in DISEASES_DATA:
            session.add(Disease(**d))

        await session.commit()
        print(f"Seeded {len(users)} users and {len(DISEASES_DATA)} diseases successfully.")


if __name__ == "__main__":
    asyncio.run(seed())
