import json
import os

SAVE_FILE = "save_game.json"


def save_progress(cash, lang, prolog_done, cars, maps):
    data = {
        "cash": cash,
        "lang": lang,
        "prolog_done": prolog_done,
        "cars": [
            {
                "owned": c.get("owned", False),
                "engine_lvl": c.get("engine_lvl", 1),
                "tire_lvl": c.get("tire_lvl", 1),
                "kit_lvl": c.get("kit_lvl", 0),
                "chip_lvl": c.get("chip_lvl", 1),
                "neon_idx": c.get("neon_idx", 0),
                "paint_idx": c.get("paint_idx", 0),
                "color": list(c.get("color", (1, 1, 1, 1)))
            }
            for c in cars
        ],
        "maps": [m.get("unlocked", False) for m in maps]
    }
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)


def load_progress(cars, maps):
    if not os.path.exists(SAVE_FILE):
        return 1000, "RU", False
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for i, c_state in enumerate(data.get("cars", [])):
            if i < len(cars):
                cars[i]["owned"] = c_state["owned"]
                cars[i]["engine_lvl"] = c_state["engine_lvl"]
                cars[i]["tire_lvl"] = c_state["tire_lvl"]
                cars[i]["kit_lvl"] = c_state["kit_lvl"]
                cars[i]["chip_lvl"] = c_state.get("chip_lvl", 1)
                cars[i]["neon_idx"] = c_state["neon_idx"]
                cars[i]["paint_idx"] = c_state.get("paint_idx", 0)
                cars[i]["color"] = tuple(c_state["color"])
        for i, m_unlocked in enumerate(data.get("maps", [])):
            if i < len(maps):
                maps[i]["unlocked"] = m_unlocked
        return data.get("cash", 1000), data.get("lang", "RU"), data.get("prolog_done", False)
    except Exception:
        return 1000, "RU", False


def reset_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)
