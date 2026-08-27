"""E2E backend tests for APL TELECOM Hotspot admin API."""
import io
import os
import zipfile
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://mikrotik-connect-7.preview.emergentagent.com').rstrip('/')
ADMIN_EMAIL = "admin@apltelecom.com.br"
ADMIN_PASSWORD = "apl@2025"


@pytest.fixture(scope="module")
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture(scope="module")
def auth_client(client):
    r = client.post(f"{BASE_URL}/api/auth/login",
                    json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    return client


# ---------------- auth
class TestAuth:
    def test_login_success(self, client):
        r = client.post(f"{BASE_URL}/api/auth/login",
                        json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == ADMIN_EMAIL
        assert "token" in data
        # httpOnly cookie
        assert "access_token" in client.cookies.get_dict()

    def test_login_invalid(self):
        r = requests.post(f"{BASE_URL}/api/auth/login",
                          json={"email": ADMIN_EMAIL, "password": "wrong"})
        assert r.status_code == 401

    def test_me(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/auth/me")
        assert r.status_code == 200
        assert r.json()["email"] == ADMIN_EMAIL

    def test_me_unauth(self):
        r = requests.get(f"{BASE_URL}/api/auth/me")
        assert r.status_code == 401

    def test_protected_plans_requires_auth(self):
        r = requests.get(f"{BASE_URL}/api/admin/plans")
        assert r.status_code == 401


# ---------------- plans crud
class TestPlans:
    created_id = None

    def test_list_plans_seeded(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/admin/plans")
        assert r.status_code == 200
        plans = r.json()
        assert len(plans) >= 3
        names = [p["name"] for p in plans]
        assert any("Turbo" in n for n in names)

    def test_create_plan(self, auth_client):
        payload = {"name": "TEST_Plan_E2E", "speed": "500 MEGA", "price": "88,88",
                   "period": "/mês", "features": ["f1", "f2"],
                   "highlighted": False, "active": True, "order": 99}
        r = auth_client.post(f"{BASE_URL}/api/admin/plans", json=payload)
        assert r.status_code == 200
        d = r.json()
        assert d["name"] == "TEST_Plan_E2E"
        assert d["speed"] == "500 MEGA"
        assert "id" in d
        TestPlans.created_id = d["id"]

        # verify persistence
        r2 = auth_client.get(f"{BASE_URL}/api/admin/plans")
        assert any(p["id"] == TestPlans.created_id for p in r2.json())

    def test_update_plan(self, auth_client):
        assert TestPlans.created_id
        payload = {"name": "TEST_Plan_E2E_UPDATED", "speed": "600 MEGA", "price": "99,99",
                   "period": "/mês", "features": ["u1"], "highlighted": True,
                   "active": True, "order": 99}
        r = auth_client.put(f"{BASE_URL}/api/admin/plans/{TestPlans.created_id}", json=payload)
        assert r.status_code == 200
        assert r.json()["name"] == "TEST_Plan_E2E_UPDATED"
        assert r.json()["highlighted"] is True

    def test_delete_plan(self, auth_client):
        assert TestPlans.created_id
        r = auth_client.delete(f"{BASE_URL}/api/admin/plans/{TestPlans.created_id}")
        assert r.status_code == 200
        r2 = auth_client.get(f"{BASE_URL}/api/admin/plans")
        assert not any(p["id"] == TestPlans.created_id for p in r2.json())


# ---------------- settings & ad
class TestSettingsAd:
    def test_get_settings(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/admin/settings")
        assert r.status_code == 200
        d = r.json()
        assert d["company_name"] == "APL TELECOM"
        assert "free_minutes" in d

    def test_update_settings(self, auth_client):
        cur = auth_client.get(f"{BASE_URL}/api/admin/settings").json()
        payload = {**{k: cur.get(k) for k in
                     ["company_name", "whatsapp", "phone_display", "address",
                      "primary_color", "free_minutes", "api_base"]}}
        payload["phone_display"] = "(99) 8888-7777"
        payload["free_minutes"] = 20
        r = auth_client.put(f"{BASE_URL}/api/admin/settings", json=payload)
        assert r.status_code == 200
        assert r.json()["phone_display"] == "(99) 8888-7777"
        assert r.json()["free_minutes"] == 20
        # restore
        payload["phone_display"] = cur["phone_display"]
        payload["free_minutes"] = cur["free_minutes"]
        auth_client.put(f"{BASE_URL}/api/admin/settings", json=payload)

    def test_get_ad(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/admin/ad")
        assert r.status_code == 200
        assert "title" in r.json()

    def test_update_ad(self, auth_client):
        payload = {"title": "TEST_AD", "subtitle": "sub", "image_url": "",
                   "countdown_seconds": 10, "enabled": True}
        r = auth_client.put(f"{BASE_URL}/api/admin/ad", json=payload)
        assert r.status_code == 200
        assert r.json()["title"] == "TEST_AD"
        assert r.json()["countdown_seconds"] == 10


# ---------------- stats + public access
class TestStats:
    def test_public_access_logged(self, client):
        r = requests.post(f"{BASE_URL}/api/public/access",
                          json={"mac": "aa:bb:cc:dd:ee:ff", "event": "free_granted"})
        assert r.status_code == 200

    def test_stats(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/admin/stats")
        assert r.status_code == 200
        d = r.json()
        for k in ("total", "granted", "today", "unique_devices", "series"):
            assert k in d
        assert len(d["series"]) == 7
        assert d["granted"] >= 1

    def test_public_config(self):
        r = requests.get(f"{BASE_URL}/api/public/config")
        assert r.status_code == 200
        d = r.json()
        assert "settings" in d and "plans" in d and "ad" in d
        assert d["settings"]["company_name"] == "APL TELECOM"


# ---------------- mikrotik
class TestMikrotik:
    def test_preview_html(self, auth_client):
        r = auth_client.get(f"{BASE_URL}/api/admin/mikrotik/preview")
        assert r.status_code == 200
        assert "text/html" in r.headers.get("content-type", "")
        assert "APL TELECOM" in r.text

    def test_download_zip_contains_new_plan(self, auth_client):
        # create a distinctive plan first
        payload = {"name": "TEST_ZipPlan", "speed": "999 MEGA", "price": "12,34",
                   "period": "/mês", "features": ["ZFEAT"], "highlighted": False,
                   "active": True, "order": 1}
        created = auth_client.post(f"{BASE_URL}/api/admin/plans", json=payload).json()
        pid = created["id"]
        try:
            r = auth_client.get(f"{BASE_URL}/api/admin/mikrotik/download")
            assert r.status_code == 200
            assert r.headers.get("content-type", "").startswith("application/zip")
            z = zipfile.ZipFile(io.BytesIO(r.content))
            names = set(z.namelist())
            expected = {"login.html", "alogin.html", "status.html",
                        "logout.html", "error.html", "LEIA-ME.txt"}
            assert expected.issubset(names), f"missing files: {expected - names}"
            login_html = z.read("login.html").decode()
            assert "TEST_ZipPlan" in login_html
            assert "999 MEGA" in login_html
        finally:
            auth_client.delete(f"{BASE_URL}/api/admin/plans/{pid}")


# ---------------- logout
class TestLogout:
    def test_logout_clears_cookie(self):
        s = requests.Session()
        s.post(f"{BASE_URL}/api/auth/login",
               json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        r = s.post(f"{BASE_URL}/api/auth/logout")
        assert r.status_code == 200
        r2 = s.get(f"{BASE_URL}/api/auth/me")
        assert r2.status_code == 401
