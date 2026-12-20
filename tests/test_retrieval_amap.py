"""retrieval 高德补全与行政区标注回归。

覆盖：
- BuildingEvidence 携带 district 行政区字段（逆地理标注落点）；
- 高德 ready 时，retrieve_buildings 对有坐标的入选建筑写 district，
  不再因模型缺字段抛 AttributeError。
"""
from redtrip_curator import amap_client, geocode, retrieval
from redtrip_curator.models import BuildingEvidence


def test_evidence_district_default_none():
    b = BuildingEvidence(
        buri="u-1", name="样例点", address=None, lat=31.2, lng=121.4
    )
    assert b.district is None


def test_retrieve_labels_district_without_error(monkeypatch):
    monkeypatch.setattr(retrieval, "load_corpus", lambda path=None: [])
    monkeypatch.setattr(
        geocode, "geocode_address", lambda name, city=None: (31.23, 121.47)
    )
    monkeypatch.setattr(amap_client, "_key_ready", lambda: True)
    monkeypatch.setattr(
        amap_client,
        "poi_around",
        lambda lng, lat, radius=2000, offset=25: [
            {
                "name": "测试美术馆",
                "address": "某路 1 号",
                "type": "风景名胜",
                "lat": 31.23,
                "lng": 121.47,
                "poi_id": "P1",
            }
        ],
    )
    monkeypatch.setattr(amap_client, "poi_text", lambda scene, city=None, offset=15: [])
    monkeypatch.setattr(amap_client, "district_of", lambda lng, lat: "黄浦区")

    buildings = retrieval.retrieve_buildings("外滩", k=5)

    amap = [b for b in buildings if str(b.buri).startswith("amap://")]
    assert amap, "应至少保留一条高德实时 POI"
    for b in buildings:
        if b.lat is not None and b.lng is not None:
            assert b.district == "黄浦区"
