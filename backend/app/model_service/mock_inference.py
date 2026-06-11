from __future__ import annotations

import io
import os
import json
import time
import numpy as np
from PIL import Image

from app.config import get_settings

settings = get_settings()

CROP_DISEASES = [
    {"name": "稻瘟病", "category": "真菌病害", "crop": "水稻", "color_profile": "brown_spots_on_green", "brown_ratio_range": (0.15, 0.40), "green_ratio_range": (0.3, 0.6)},
    {"name": "水稻纹枯病", "category": "真菌病害", "crop": "水稻", "color_profile": "grey_brown_lesion", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.4, 0.7)},
    {"name": "小麦锈病", "category": "真菌病害", "crop": "小麦", "color_profile": "rust_orange", "brown_ratio_range": (0.20, 0.50), "green_ratio_range": (0.2, 0.5)},
    {"name": "小麦白粉病", "category": "真菌病害", "crop": "小麦", "color_profile": "white_powder", "brown_ratio_range": (0.0, 0.15), "green_ratio_range": (0.3, 0.6)},
    {"name": "玉米大斑病", "category": "真菌病害", "crop": "玉米", "color_profile": "large_brown_spots", "brown_ratio_range": (0.25, 0.55), "green_ratio_range": (0.2, 0.5)},
    {"name": "玉米螟虫害", "category": "虫害", "crop": "玉米", "color_profile": "hole_damage", "brown_ratio_range": (0.05, 0.20), "green_ratio_range": (0.5, 0.8)},
    {"name": "番茄早疫病", "category": "真菌病害", "crop": "番茄", "color_profile": "concentric_rings", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.3, 0.6)},
    {"name": "番茄晚疫病", "category": "真菌病害", "crop": "番茄", "color_profile": "water_soaked_dark", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.2, 0.5)},
    {"name": "黄瓜霜霉病", "category": "真菌病害", "crop": "黄瓜", "color_profile": "angular_yellow", "brown_ratio_range": (0.05, 0.20), "green_ratio_range": (0.4, 0.7)},
    {"name": "葡萄灰霉病", "category": "真菌病害", "crop": "葡萄", "color_profile": "grey_mold", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.1, 0.4)},
    {"name": "苹果褐斑病", "category": "真菌病害", "crop": "苹果", "color_profile": "brown_irregular", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.2, 0.5)},
    {"name": "柑橘黄龙病", "category": "细菌病害", "crop": "柑橘", "color_profile": "mottled_yellow", "brown_ratio_range": (0.05, 0.15), "green_ratio_range": (0.2, 0.5)},
    {"name": "棉花枯萎病", "category": "真菌病害", "crop": "棉花", "color_profile": "wilting_brown", "brown_ratio_range": (0.30, 0.60), "green_ratio_range": (0.1, 0.3)},
    {"name": "大豆花叶病毒病", "category": "病毒病害", "crop": "大豆", "color_profile": "mosaic_pattern", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.5, 0.8)},
    {"name": "马铃薯晚疫病", "category": "真菌病害", "crop": "马铃薯", "color_profile": "dark_lesion", "brown_ratio_range": (0.25, 0.50), "green_ratio_range": (0.2, 0.5)},
    {"name": "蚜虫害", "category": "虫害", "crop": "多种作物", "color_profile": "curled_leaves", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.5, 0.8)},
    {"name": "红蜘蛛害", "category": "虫害", "crop": "多种作物", "color_profile": "speckled_grey", "brown_ratio_range": (0.05, 0.15), "green_ratio_range": (0.4, 0.7)},
    {"name": "叶斑病", "category": "真菌病害", "crop": "多种作物", "color_profile": "scattered_spots", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.4, 0.7)},
    {"name": "根腐病", "category": "真菌病害", "crop": "多种作物", "color_profile": "dark_base", "brown_ratio_range": (0.35, 0.65), "green_ratio_range": (0.1, 0.3)},
    {"name": "健康(无病害)", "category": "健康", "crop": "多种作物", "color_profile": "healthy_green", "brown_ratio_range": (0.0, 0.05), "green_ratio_range": (0.6, 0.95)},
    # --- Expanded diseases (20-79) ---
    {"name": "水稻细菌性条斑病", "category": "细菌病害", "crop": "水稻", "color_profile": "brown_streaks", "brown_ratio_range": (0.12, 0.35), "green_ratio_range": (0.35, 0.65)},
    {"name": "葡萄黑痘病", "category": "真菌病害", "crop": "葡萄", "color_profile": "black_sunken_spot_grape", "brown_ratio_range": (0.25, 0.50), "green_ratio_range": (0.15, 0.40)},
    {"name": "水稻白叶枯病", "category": "细菌病害", "crop": "水稻", "color_profile": "white_dry_tips", "brown_ratio_range": (0.08, 0.25), "green_ratio_range": (0.3, 0.6)},
    {"name": "水稻稻曲病", "category": "真菌病害", "crop": "水稻", "color_profile": "yellow_green_balls", "brown_ratio_range": (0.02, 0.12), "green_ratio_range": (0.4, 0.7)},
    {"name": "水稻恶苗病", "category": "真菌病害", "crop": "水稻", "color_profile": "elongated_pale", "brown_ratio_range": (0.05, 0.18), "green_ratio_range": (0.35, 0.65)},
    {"name": "水稻褐飞虱害", "category": "虫害", "crop": "水稻", "color_profile": "brown_base_damage", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.25, 0.55)},
    {"name": "小麦赤霉病", "category": "真菌病害", "crop": "小麦", "color_profile": "pink_orange_head", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.2, 0.5)},
    {"name": "小麦纹枯病", "category": "真菌病害", "crop": "小麦", "color_profile": "brown_sheath_lesion", "brown_ratio_range": (0.15, 0.38), "green_ratio_range": (0.3, 0.6)},
    {"name": "小麦全蚀病", "category": "真菌病害", "crop": "小麦", "color_profile": "dark_root_black", "brown_ratio_range": (0.30, 0.55), "green_ratio_range": (0.15, 0.4)},
    {"name": "小麦蚜虫害", "category": "虫害", "crop": "小麦", "color_profile": "curled_wheat", "brown_ratio_range": (0.03, 0.12), "green_ratio_range": (0.45, 0.75)},
    {"name": "小麦吸浆虫害", "category": "虫害", "crop": "小麦", "color_profile": "shriveled_grain", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.25, 0.5)},
    {"name": "玉米小斑病", "category": "真菌病害", "crop": "玉米", "color_profile": "small_brown_spots", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.35, 0.65)},
    {"name": "玉米锈病", "category": "真菌病害", "crop": "玉米", "color_profile": "rust_pustules", "brown_ratio_range": (0.18, 0.42), "green_ratio_range": (0.25, 0.55)},
    {"name": "玉米穗腐病", "category": "真菌病害", "crop": "玉米", "color_profile": "ear_rot_pink", "brown_ratio_range": (0.20, 0.50), "green_ratio_range": (0.1, 0.35)},
    {"name": "玉米灰斑病", "category": "真菌病害", "crop": "玉米", "color_profile": "grey_rectangular", "brown_ratio_range": (0.08, 0.25), "green_ratio_range": (0.35, 0.6)},
    {"name": "玉米粘虫害", "category": "虫害", "crop": "玉米", "color_profile": "chewed_edges", "brown_ratio_range": (0.05, 0.18), "green_ratio_range": (0.45, 0.75)},
    {"name": "番茄灰霉病", "category": "真菌病害", "crop": "番茄", "color_profile": "grey_fuzzy", "brown_ratio_range": (0.12, 0.30), "green_ratio_range": (0.2, 0.5)},
    {"name": "番茄病毒病", "category": "病毒病害", "crop": "番茄", "color_profile": "mosaic_curled", "brown_ratio_range": (0.02, 0.12), "green_ratio_range": (0.4, 0.7)},
    {"name": "番茄青枯病", "category": "细菌病害", "crop": "番茄", "color_profile": "wilting_green", "brown_ratio_range": (0.05, 0.20), "green_ratio_range": (0.35, 0.6)},
    {"name": "番茄叶霉病", "category": "真菌病害", "crop": "番茄", "color_profile": "brown_underleaf", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.3, 0.55)},
    {"name": "番茄白粉虱害", "category": "虫害", "crop": "番茄", "color_profile": "white_spots_under", "brown_ratio_range": (0.0, 0.08), "green_ratio_range": (0.5, 0.8)},
    {"name": "黄瓜白粉病", "category": "真菌病害", "crop": "黄瓜", "color_profile": "white_powder_cucumber", "brown_ratio_range": (0.0, 0.12), "green_ratio_range": (0.35, 0.65)},
    {"name": "黄瓜枯萎病", "category": "真菌病害", "crop": "黄瓜", "color_profile": "wilting_cucumber", "brown_ratio_range": (0.25, 0.50), "green_ratio_range": (0.15, 0.4)},
    {"name": "黄瓜细菌性角斑病", "category": "细菌病害", "crop": "黄瓜", "color_profile": "angular_water_spots", "brown_ratio_range": (0.08, 0.22), "green_ratio_range": (0.4, 0.65)},
    {"name": "黄瓜蓟马害", "category": "虫害", "crop": "黄瓜", "color_profile": "silver_streaks", "brown_ratio_range": (0.02, 0.10), "green_ratio_range": (0.45, 0.7)},
    {"name": "辣椒疫病", "category": "真菌病害", "crop": "辣椒", "color_profile": "dark_water_soaked", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.2, 0.5)},
    {"name": "辣椒炭疽病", "category": "真菌病害", "crop": "辣椒", "color_profile": "sunken_dark_circles", "brown_ratio_range": (0.15, 0.40), "green_ratio_range": (0.2, 0.45)},
    {"name": "辣椒病毒病", "category": "病毒病害", "crop": "辣椒", "color_profile": "mosaic_pepper", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.4, 0.7)},
    {"name": "茄子黄萎病", "category": "真菌病害", "crop": "茄子", "color_profile": "half_wilt_yellow", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.25, 0.5)},
    {"name": "茄子褐纹病", "category": "真菌病害", "crop": "茄子", "color_profile": "brown_concentric", "brown_ratio_range": (0.18, 0.40), "green_ratio_range": (0.2, 0.5)},
    {"name": "西瓜枯萎病", "category": "真菌病害", "crop": "西瓜", "color_profile": "wilting_vine", "brown_ratio_range": (0.25, 0.50), "green_ratio_range": (0.15, 0.4)},
    {"name": "西瓜炭疽病", "category": "真菌病害", "crop": "西瓜", "color_profile": "dark_sunken_fruit", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.15, 0.4)},
    {"name": "草莓灰霉病", "category": "真菌病害", "crop": "草莓", "color_profile": "grey_fruit_mold", "brown_ratio_range": (0.10, 0.30), "green_ratio_range": (0.15, 0.4)},
    {"name": "草莓白粉病", "category": "真菌病害", "crop": "草莓", "color_profile": "white_leaf_curl", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.3, 0.6)},
    {"name": "葡萄霜霉病", "category": "真菌病害", "crop": "葡萄", "color_profile": "oily_spot_white_under", "brown_ratio_range": (0.05, 0.20), "green_ratio_range": (0.3, 0.6)},
    {"name": "葡萄白腐病", "category": "真菌病害", "crop": "葡萄", "color_profile": "white_rot_cluster", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.1, 0.35)},
    {"name": "苹果斑点落叶病", "category": "真菌病害", "crop": "苹果", "color_profile": "spotted_defoliation", "brown_ratio_range": (0.15, 0.38), "green_ratio_range": (0.25, 0.55)},
    {"name": "苹果轮纹病", "category": "真菌病害", "crop": "苹果", "color_profile": "ring_rot_fruit", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.1, 0.35)},
    {"name": "苹果腐烂病", "category": "真菌病害", "crop": "苹果", "color_profile": "bark_canker_dark", "brown_ratio_range": (0.30, 0.60), "green_ratio_range": (0.05, 0.25)},
    {"name": "梨黑星病", "category": "真菌病害", "crop": "梨", "color_profile": "black_spot_velvet", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.2, 0.5)},
    {"name": "梨锈病", "category": "真菌病害", "crop": "梨", "color_profile": "orange_rust_pear", "brown_ratio_range": (0.15, 0.38), "green_ratio_range": (0.25, 0.55)},
    {"name": "桃褐腐病", "category": "真菌病害", "crop": "桃", "color_profile": "brown_rot_fruit", "brown_ratio_range": (0.25, 0.55), "green_ratio_range": (0.1, 0.3)},
    {"name": "桃流胶病", "category": "真菌病害", "crop": "桃", "color_profile": "gum_exudate_brown", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.15, 0.4)},
    {"name": "柑橘溃疡病", "category": "细菌病害", "crop": "柑橘", "color_profile": "raised_corky_spots", "brown_ratio_range": (0.10, 0.28), "green_ratio_range": (0.3, 0.6)},
    {"name": "柑橘疮痂病", "category": "真菌病害", "crop": "柑橘", "color_profile": "raised_scab_bumps", "brown_ratio_range": (0.08, 0.25), "green_ratio_range": (0.3, 0.6)},
    {"name": "柑橘红蜘蛛害", "category": "虫害", "crop": "柑橘", "color_profile": "speckled_citrus", "brown_ratio_range": (0.05, 0.15), "green_ratio_range": (0.35, 0.65)},
    {"name": "花生叶斑病", "category": "真菌病害", "crop": "花生", "color_profile": "dark_circular_spots", "brown_ratio_range": (0.12, 0.32), "green_ratio_range": (0.3, 0.6)},
    {"name": "花生锈病", "category": "真菌病害", "crop": "花生", "color_profile": "rust_peanut", "brown_ratio_range": (0.18, 0.40), "green_ratio_range": (0.25, 0.5)},
    {"name": "大豆锈病", "category": "真菌病害", "crop": "大豆", "color_profile": "rust_soybean", "brown_ratio_range": (0.15, 0.38), "green_ratio_range": (0.25, 0.55)},
    {"name": "大豆根腐病", "category": "真菌病害", "crop": "大豆", "color_profile": "dark_root_soybean", "brown_ratio_range": (0.30, 0.55), "green_ratio_range": (0.1, 0.3)},
    {"name": "棉花黄萎病", "category": "真菌病害", "crop": "棉花", "color_profile": "yellow_wilt_cotton", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.2, 0.5)},
    {"name": "棉铃虫害", "category": "虫害", "crop": "棉花", "color_profile": "boll_hole_damage", "brown_ratio_range": (0.10, 0.28), "green_ratio_range": (0.3, 0.55)},
    {"name": "油菜菌核病", "category": "真菌病害", "crop": "油菜", "color_profile": "white_stem_rot", "brown_ratio_range": (0.10, 0.28), "green_ratio_range": (0.3, 0.6)},
    {"name": "油菜霜霉病", "category": "真菌病害", "crop": "油菜", "color_profile": "yellow_downy_rape", "brown_ratio_range": (0.05, 0.20), "green_ratio_range": (0.35, 0.65)},
    {"name": "甘蔗花叶病", "category": "病毒病害", "crop": "甘蔗", "color_profile": "mosaic_sugarcane", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.45, 0.75)},
    {"name": "甘蔗锈病", "category": "真菌病害", "crop": "甘蔗", "color_profile": "rust_sugarcane", "brown_ratio_range": (0.18, 0.40), "green_ratio_range": (0.25, 0.55)},
    {"name": "烟草花叶病毒病", "category": "病毒病害", "crop": "烟草", "color_profile": "mosaic_tobacco", "brown_ratio_range": (0.0, 0.10), "green_ratio_range": (0.4, 0.7)},
    {"name": "烟草黑胫病", "category": "真菌病害", "crop": "烟草", "color_profile": "black_shank", "brown_ratio_range": (0.30, 0.55), "green_ratio_range": (0.1, 0.3)},
    {"name": "茶树炭疽病", "category": "真菌病害", "crop": "茶", "color_profile": "brown_edge_lesion", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.3, 0.6)},
    {"name": "茶树小绿叶蝉害", "category": "虫害", "crop": "茶", "color_profile": "leaf_edge_scorch", "brown_ratio_range": (0.08, 0.22), "green_ratio_range": (0.4, 0.65)},
    {"name": "白菜软腐病", "category": "细菌病害", "crop": "白菜", "color_profile": "water_rot_soft", "brown_ratio_range": (0.15, 0.38), "green_ratio_range": (0.2, 0.5)},
    {"name": "白菜霜霉病", "category": "真菌病害", "crop": "白菜", "color_profile": "yellow_patches_downy", "brown_ratio_range": (0.05, 0.18), "green_ratio_range": (0.35, 0.6)},
    {"name": "斜纹夜蛾害", "category": "虫害", "crop": "多种作物", "color_profile": "large_holes_leaves", "brown_ratio_range": (0.05, 0.18), "green_ratio_range": (0.4, 0.7)},
    {"name": "稻纵卷叶螟害", "category": "虫害", "crop": "水稻", "color_profile": "rolled_leaves_rice", "brown_ratio_range": (0.05, 0.15), "green_ratio_range": (0.45, 0.75)},
    {"name": "地老虎害", "category": "虫害", "crop": "多种作物", "color_profile": "cut_seedling", "brown_ratio_range": (0.20, 0.45), "green_ratio_range": (0.2, 0.5)},
    {"name": "线虫病害", "category": "虫害", "crop": "多种作物", "color_profile": "root_knot_stunted", "brown_ratio_range": (0.15, 0.35), "green_ratio_range": (0.25, 0.5)},
    # index 80: Unknown sentinel class
    {"name": "未知病害", "category": "未知", "crop": "未知", "color_profile": "unknown", "brown_ratio_range": (0.0, 1.0), "green_ratio_range": (0.0, 1.0)},
]

UNKNOWN_CLASS_INDEX = 80

CATEGORY_UNKNOWN_THRESHOLDS = {
    "小麦": 0.25,
    "水稻": 0.30,
    "玉米": 0.30,
    "葡萄": 0.28,
    "default": 0.35,
}


def _get_dynamic_threshold(crop: str) -> float:
    return CATEGORY_UNKNOWN_THRESHOLDS.get(crop, CATEGORY_UNKNOWN_THRESHOLDS["default"])


class EpisodicMemory:
    """
    Incremental learning support via episodic memory replay.
    Stores feature-label pairs from confirmed diagnoses to refine
    scoring for newly added classes.
    """

    def __init__(self, memory_dir: str | None = None):
        self._memory_dir = memory_dir or os.path.join(
            os.path.dirname(__file__), "episodic_memory"
        )
        self._memory: dict[int, list[dict]] = {}
        self._loaded = False

    def _ensure_loaded(self):
        if self._loaded:
            return
        self._loaded = True
        if not os.path.isdir(self._memory_dir):
            os.makedirs(self._memory_dir, exist_ok=True)
            return
        index_path = os.path.join(self._memory_dir, "index.json")
        if not os.path.isfile(index_path):
            return
        with open(index_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        for class_idx_str, episodes in raw.items():
            self._memory[int(class_idx_str)] = episodes

    def get_class_prototypes(self, class_idx: int) -> list[dict]:
        self._ensure_loaded()
        return self._memory.get(class_idx, [])

    def add_episode(self, class_idx: int, features: dict):
        self._ensure_loaded()
        if class_idx not in self._memory:
            self._memory[class_idx] = []
        self._memory[class_idx].append(features)
        if len(self._memory[class_idx]) > 50:
            self._memory[class_idx] = self._memory[class_idx][-50:]
        self._persist()

    def _persist(self):
        os.makedirs(self._memory_dir, exist_ok=True)
        index_path = os.path.join(self._memory_dir, "index.json")
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(self._memory, f, ensure_ascii=False)

    def compute_prototype_boost(self, class_idx: int, features: dict) -> float:
        prototypes = self.get_class_prototypes(class_idx)
        if not prototypes:
            return 0.0
        similarities = []
        for proto in prototypes[-10:]:
            sim = 0.0
            for key in ("brown_ratio", "green_ratio", "yellow_ratio", "white_ratio", "edge_density", "texture_energy"):
                if key in proto and key in features:
                    sim += 1.0 - abs(proto[key] - features[key])
            similarities.append(sim / 6.0)
        return max(similarities) * 0.5


_episodic_memory = EpisodicMemory()


def _extract_image_features(image_data: bytes) -> dict:
    img = Image.open(io.BytesIO(image_data))
    if img.mode != "RGB":
        img = img.convert("RGB")
    img = img.resize((224, 224), Image.Resampling.LANCZOS)
    pixels = np.array(img, dtype=np.float32)

    r_channel = pixels[:, :, 0]
    g_channel = pixels[:, :, 1]
    b_channel = pixels[:, :, 2]

    r_mean = r_channel.mean() / 255.0
    g_mean = g_channel.mean() / 255.0
    b_mean = b_channel.mean() / 255.0
    brightness = (r_mean + g_mean + b_mean) / 3.0

    green_ratio = g_mean / (r_mean + g_mean + b_mean + 1e-6)
    red_ratio = r_mean / (r_mean + g_mean + b_mean + 1e-6)

    brown_mask = (
        (r_channel > 80) & (r_channel < 200) &
        (g_channel > 40) & (g_channel < 150) &
        (b_channel < 100) &
        (r_channel > g_channel)
    )
    brown_ratio = brown_mask.sum() / (224 * 224)

    yellow_mask = (
        (r_channel > 150) & (g_channel > 150) & (b_channel < 100)
    )
    yellow_ratio = yellow_mask.sum() / (224 * 224)

    white_mask = (
        (r_channel > 200) & (g_channel > 200) & (b_channel > 200)
    )
    white_ratio = white_mask.sum() / (224 * 224)

    r_std = r_channel.std() / 255.0
    g_std = g_channel.std() / 255.0
    texture_energy = (r_std + g_std) / 2.0

    grey = pixels.mean(axis=2)
    dx = np.diff(grey, axis=1)
    dy = np.diff(grey, axis=0)
    edge_density = (np.abs(dx).mean() + np.abs(dy).mean()) / 255.0

    return {
        "r_mean": float(r_mean),
        "g_mean": float(g_mean),
        "b_mean": float(b_mean),
        "brightness": float(brightness),
        "green_ratio": float(green_ratio),
        "red_ratio": float(red_ratio),
        "brown_ratio": float(brown_ratio),
        "yellow_ratio": float(yellow_ratio),
        "white_ratio": float(white_ratio),
        "texture_energy": float(texture_energy),
        "edge_density": float(edge_density),
    }


def _compute_disease_scores(features: dict) -> list[tuple[int, float]]:
    scores = []
    for idx, disease in enumerate(CROP_DISEASES):
        if idx == UNKNOWN_CLASS_INDEX:
            continue
        score = 0.0

        brown_lo, brown_hi = disease["brown_ratio_range"]
        green_lo, green_hi = disease["green_ratio_range"]

        brown_val = features["brown_ratio"]
        if brown_lo <= brown_val <= brown_hi:
            mid = (brown_lo + brown_hi) / 2
            spread = (brown_hi - brown_lo) / 2
            score += 1.0 - abs(brown_val - mid) / (spread + 1e-6)
        else:
            dist = min(abs(brown_val - brown_lo), abs(brown_val - brown_hi))
            score -= dist * 2.0

        green_val = features["green_ratio"]
        if green_lo <= green_val <= green_hi:
            mid = (green_lo + green_hi) / 2
            spread = (green_hi - green_lo) / 2
            score += 1.0 - abs(green_val - mid) / (spread + 1e-6)
        else:
            dist = min(abs(green_val - green_lo), abs(green_val - green_hi))
            score -= dist * 2.0

        profile = disease["color_profile"]
        if "black" in profile and "sunken" in profile:
            score += features["brown_ratio"] * 2.0
            score += (1.0 - features["brightness"]) * 2.0
            score -= features["white_ratio"] * 1.5
        elif "oily" in profile and "white_under" in profile:
            score += features["white_ratio"] * 1.8
            score += features["green_ratio"] * 1.0
            score -= features["brown_ratio"] * 1.0
        elif "brown" in profile or "rust" in profile:
            score += features["brown_ratio"] * 1.5
        if "yellow" in profile or "mottled" in profile:
            score += features["yellow_ratio"] * 2.0
        if "white" in profile or "powder" in profile:
            score += features["white_ratio"] * 2.5
        if "healthy" in profile:
            score += features["green_ratio"] * 2.0
            score -= features["brown_ratio"] * 3.0
        if "hole" in profile or "curled" in profile or "chewed" in profile:
            score += features["edge_density"] * 1.5
        if "dark" in profile or "wilting" in profile or "rot" in profile:
            score += (1.0 - features["brightness"]) * 1.5
        if "mosaic" in profile:
            score += features["texture_energy"] * 2.0
        if "silver" in profile or "scorch" in profile:
            score += features["edge_density"] * 1.2

        score += features["texture_energy"] * 0.3

        episodic_boost = _episodic_memory.compute_prototype_boost(idx, features)
        score += episodic_boost

        scores.append((idx, score))

    return scores


class CropClassifier:
    def __init__(self, model_version: str = "v2.1.0"):
        self.model_version = model_version

    def predict(self, image_data: bytes) -> dict:
        start = time.perf_counter()

        features = _extract_image_features(image_data)
        raw_scores = _compute_disease_scores(features)

        raw_scores.sort(key=lambda x: x[1], reverse=True)
        top_scores = raw_scores[:3]

        max_score = top_scores[0][1]
        min_score = raw_scores[-1][1]
        score_range = max_score - min_score if max_score != min_score else 1.0

        normalized = [(idx, (s - min_score) / score_range) for idx, s in top_scores]
        total = sum(s for _, s in normalized)
        if total == 0:
            total = 1.0

        confidences = []
        for idx, s in normalized:
            conf = s / total
            conf = max(0.01, min(0.99, conf))
            confidences.append((idx, conf))

        top1_conf = confidences[0][1]
        if top1_conf < 0.5:
            boost = 0.5 - top1_conf + 0.1
            confidences[0] = (confidences[0][0], min(0.95, top1_conf + boost))
            remaining = 1.0 - confidences[0][1]
            old_sum = sum(c for _, c in confidences[1:])
            if old_sum > 0:
                for i in range(1, len(confidences)):
                    confidences[i] = (confidences[i][0], (confidences[i][1] / old_sum) * remaining)
            else:
                confidences[1] = (confidences[1][0], remaining * 0.6)
                confidences[2] = (confidences[2][0], remaining * 0.4)

        top1_idx = confidences[0][0]
        top1_crop = CROP_DISEASES[top1_idx]["crop"]
        threshold = _get_dynamic_threshold(top1_crop)
        is_unknown = confidences[0][1] < threshold

        inference_ms = int((time.perf_counter() - start) * 1000)

        predictions = []
        for idx, conf in confidences:
            disease = CROP_DISEASES[idx]
            predictions.append({
                "disease": disease["name"],
                "confidence": round(conf, 4),
                "category": disease["category"],
                "crop": disease["crop"],
            })

        return {
            "predictions": predictions,
            "model_version": self.model_version,
            "inference_time_ms": inference_ms,
            "features": features,
            "is_unknown": is_unknown,
            "dynamic_threshold": threshold,
            "num_classes": len(CROP_DISEASES),
        }

    def record_feedback(self, class_idx: int, features: dict):
        _episodic_memory.add_episode(class_idx, features)


class MultimodalFusionClassifier:
    """
    Combines image classification with environmental time-series data.
    Gracefully degrades to image-only if env data is unavailable.
    """

    def __init__(self, model_version: str = "fusion_v1.1"):
        self.model_version = model_version
        self._image_classifier = CropClassifier()

    def predict(self, image_data: bytes, env_readings: list[dict] | None = None) -> dict:
        start = time.perf_counter()

        image_result = self._image_classifier.predict(image_data)
        image_predictions = image_result["predictions"]
        image_top1_conf = image_predictions[0]["confidence"]

        if not env_readings:
            image_result["model_version"] = self.model_version
            image_result["fusion_metadata"] = {
                "image_only_confidence": image_top1_conf,
                "fusion_confidence": image_top1_conf,
                "improvement_delta": 0.0,
                "env_factors": None,
                "degraded": True,
            }
            return image_result

        env_factors = self._aggregate_env(env_readings)
        boosted_predictions = self._apply_env_boost(image_predictions, env_factors)

        fusion_top1_conf = boosted_predictions[0]["confidence"]
        improvement_delta = fusion_top1_conf - image_top1_conf
        inference_ms = int((time.perf_counter() - start) * 1000)

        top1_crop = boosted_predictions[0]["crop"]
        threshold = _get_dynamic_threshold(top1_crop)
        is_unknown = fusion_top1_conf < threshold

        return {
            "predictions": boosted_predictions,
            "model_version": self.model_version,
            "inference_time_ms": inference_ms,
            "features": image_result["features"],
            "is_unknown": is_unknown,
            "dynamic_threshold": threshold,
            "fusion_metadata": {
                "image_only_confidence": image_top1_conf,
                "fusion_confidence": fusion_top1_conf,
                "improvement_delta": round(improvement_delta, 4),
                "env_factors": env_factors,
                "degraded": False,
            },
            "num_classes": len(CROP_DISEASES),
        }

    def _aggregate_env(self, readings: list[dict]) -> dict:
        temps = [r.get("temperature") for r in readings if r.get("temperature") is not None]
        humids = [r.get("humidity") for r in readings if r.get("humidity") is not None]
        rains = [r.get("rainfall") for r in readings if r.get("rainfall") is not None]
        soils = [r.get("soil_moisture") for r in readings if r.get("soil_moisture") is not None]
        return {
            "temperature": sum(temps) / len(temps) if temps else 25.0,
            "humidity": sum(humids) / len(humids) if humids else 60.0,
            "rainfall": sum(rains) if rains else 0.0,
            "soil_moisture": sum(soils) / len(soils) if soils else 50.0,
        }

    def _apply_env_boost(self, predictions: list[dict], env: dict) -> list[dict]:
        boosted = []
        for pred in predictions:
            conf = pred["confidence"]
            category = pred["category"]

            if "真菌" in category:
                if env["humidity"] > 75:
                    conf *= 1.12
                if 22 <= env["temperature"] <= 30:
                    conf *= 1.08
                if env["rainfall"] > 50:
                    conf *= 1.05
            elif "细菌" in category:
                if env["humidity"] > 80 and env["temperature"] > 28:
                    conf *= 1.15
            elif "虫害" in category:
                if env["temperature"] > 25:
                    conf *= 1.06
            elif "病毒" in category:
                if env["temperature"] > 28:
                    conf *= 1.04

            boosted.append({**pred, "confidence": round(min(0.99, conf), 4)})
        return boosted


class AnomalyDetector:
    def __init__(self, window_size: int = 24, z_threshold: float = 2.5):
        self.window_size = window_size
        self.z_threshold = z_threshold

    def detect(self, readings: list[dict]) -> list[dict]:
        anomalies = []
        if len(readings) < self.window_size:
            return anomalies

        fields = ["temperature", "humidity", "soil_moisture", "light_intensity", "wind_speed", "rainfall"]
        for field in fields:
            values = [r.get(field) for r in readings if r.get(field) is not None]
            if len(values) < self.window_size:
                continue

            window = values[-self.window_size:]
            latest = values[-1]

            mean = sum(window) / len(window)
            variance = sum((v - mean) ** 2 for v in window) / len(window)
            std = variance ** 0.5

            if std < 1e-6:
                continue

            z_score = abs(latest - mean) / std

            if len(values) >= self.window_size * 2:
                prev_window = values[-(self.window_size * 2):-self.window_size]
                prev_mean = sum(prev_window) / len(prev_window)
                trend = mean - prev_mean
                if abs(trend) > std * 0.5:
                    z_score *= 1.2

            if z_score > self.z_threshold:
                direction = "above" if latest > mean else "below"
                severity = "critical" if z_score > 4.0 else "high" if z_score > 3.5 else "medium" if z_score > 3.0 else "low"
                anomalies.append({
                    "field": field,
                    "value": round(latest, 2),
                    "z_score": round(z_score, 2),
                    "mean": round(mean, 2),
                    "std": round(std, 2),
                    "direction": direction,
                    "severity": severity,
                    "threshold": self.z_threshold,
                })

        return anomalies


class RiskPredictor:
    RISK_THRESHOLDS = {
        "temperature_high": 32.0,
        "temperature_optimal_disease": (24.0, 30.0),
        "humidity_high": 80.0,
        "rainfall_accumulated_risk": 100.0,
        "consecutive_humid_days_risk": 5,
    }

    def predict_risk(self, region: str, sensor_history: list[dict], historical_diseases: list[str]) -> dict:
        if not sensor_history:
            return self._empty_prediction(region)

        n_days = len(sensor_history)
        temps = [d.get("temperature", 25.0) for d in sensor_history]
        humids = [d.get("humidity", 60.0) for d in sensor_history]
        rainfalls = [d.get("rainfall", 0.0) for d in sensor_history]
        soil_moistures = [d.get("soil_moisture", 50.0) for d in sensor_history]

        temp_mean = sum(temps) / len(temps)
        humid_mean = sum(humids) / len(humids)
        rain_total = sum(rainfalls)
        soil_mean = sum(soil_moistures) / len(soil_moistures)

        temp_score = 0.0
        opt_lo, opt_hi = self.RISK_THRESHOLDS["temperature_optimal_disease"]
        if opt_lo <= temp_mean <= opt_hi:
            temp_score = 0.8
        elif temp_mean > opt_hi:
            temp_score = max(0.0, 0.8 - (temp_mean - opt_hi) * 0.1)
        else:
            temp_score = max(0.0, 0.8 - (opt_lo - temp_mean) * 0.1)

        temp_trend = 0.0
        if n_days >= 3:
            recent = temps[-3:]
            earlier = temps[:3] if n_days >= 6 else temps[:n_days // 2]
            temp_trend = sum(recent) / len(recent) - sum(earlier) / len(earlier)
            if temp_trend > 2.0:
                temp_score += 0.1

        humid_score = min(1.0, humid_mean / 100.0)
        consecutive_humid = 0
        max_consecutive = 0
        for h in humids:
            if h > self.RISK_THRESHOLDS["humidity_high"]:
                consecutive_humid += 1
                max_consecutive = max(max_consecutive, consecutive_humid)
            else:
                consecutive_humid = 0
        if max_consecutive >= self.RISK_THRESHOLDS["consecutive_humid_days_risk"]:
            humid_score = min(1.0, humid_score + 0.2)

        rain_score = min(1.0, rain_total / self.RISK_THRESHOLDS["rainfall_accumulated_risk"])
        soil_score = min(1.0, soil_mean / 100.0) * 0.5
        history_score = min(1.0, len(historical_diseases) * 0.15) if historical_diseases else 0.0

        weights = {
            "temperature": 0.25,
            "humidity": 0.30,
            "rainfall": 0.20,
            "soil": 0.10,
            "history": 0.15,
        }
        risk_level = (
            weights["temperature"] * temp_score +
            weights["humidity"] * humid_score +
            weights["rainfall"] * rain_score +
            weights["soil"] * soil_score +
            weights["history"] * history_score
        )
        risk_level = round(min(1.0, max(0.0, risk_level)), 3)

        confidence = min(0.95, 0.5 + n_days * 0.02)

        likely_diseases = self._rank_likely_diseases(temp_mean, humid_mean, rain_total, historical_diseases)

        return {
            "risk_level": risk_level,
            "confidence": round(confidence, 3),
            "likely_diseases": likely_diseases[:3],
            "contributing_factors": {
                "temperature_score": round(temp_score, 3),
                "humidity_score": round(humid_score, 3),
                "rainfall_score": round(rain_score, 3),
                "soil_moisture_score": round(soil_score, 3),
                "history_score": round(history_score, 3),
                "temp_trend": round(temp_trend, 2),
                "consecutive_humid_days": max_consecutive,
                "accumulated_rainfall_mm": round(rain_total, 1),
            },
            "recommendation": "高风险-立即防控" if risk_level > 0.7 else "中风险-加强监测" if risk_level > 0.4 else "低风险-常规管理",
            "prediction_basis": {
                "data_days": n_days,
                "temp_mean": round(temp_mean, 1),
                "humid_mean": round(humid_mean, 1),
            },
        }

    def _rank_likely_diseases(self, temp: float, humidity: float, rainfall: float, history: list[str]) -> list[str]:
        disease_risk = []
        for d in CROP_DISEASES:
            if d["category"] in ("健康", "未知"):
                continue
            score = 0.0
            if "真菌" in d["category"]:
                if humidity > 75:
                    score += 0.4
                if 22 <= temp <= 30:
                    score += 0.3
                if rainfall > 50:
                    score += 0.2
            elif "虫害" in d["category"]:
                if temp > 25:
                    score += 0.3
                if humidity < 70:
                    score += 0.2
            elif "细菌" in d["category"]:
                if humidity > 80 and temp > 28:
                    score += 0.5
            if d["name"] in history:
                score += 0.3
            disease_risk.append((d["name"], score))
        disease_risk.sort(key=lambda x: x[1], reverse=True)
        return [name for name, _ in disease_risk]

    def _empty_prediction(self, region: str) -> dict:
        return {
            "risk_level": 0.0,
            "confidence": 0.0,
            "likely_diseases": [],
            "contributing_factors": {},
            "recommendation": "无数据-无法预测",
            "prediction_basis": {"data_days": 0},
        }
