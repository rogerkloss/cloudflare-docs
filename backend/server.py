from dotenv import load_dotenv
from pathlib import Path
import os

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

import io
import json
import uuid
import zipfile
import logging
from datetime import datetime, timezone, timedelta
from typing import List, Optional

import bcrypt
import jwt
from bson import ObjectId
from fastapi import FastAPI, APIRouter, Request, Response, HTTPException, Depends
from fastapi.responses import StreamingResponse, HTMLResponse
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, EmailStr

import mikrotik_gen

# ---------------------------------------------------------------- DB
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ['JWT_SECRET']
JWT_ALG = "HS256"
PUBLIC_BASE_URL = os.environ.get('PUBLIC_BASE_URL', '')

app = FastAPI()
api = APIRouter(prefix="/api")
logger = logging.getLogger("apl")
logging.basicConfig(level=logging.INFO)

# ---------------------------------------------------------------- helpers
def hash_password(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

def verify_password(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode(), hashed.encode())
    except Exception:
        return False

def create_access_token(uid: str, email: str) -> str:
    payload = {"sub": uid, "email": email, "type": "access",
               "exp": datetime.now(timezone.utc) + timedelta(days=7)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

async def get_current_user(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        auth = request.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            token = auth[7:]
    if not token:
        raise HTTPException(status_code=401, detail="Não autenticado")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        user = await db.users.find_one({"_id": ObjectId(payload["sub"])})
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado")
        user["id"] = str(user["_id"])
        user.pop("_id", None)
        user.pop("password_hash", None)
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Sessão expirada")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")

def set_auth_cookie(resp: Response, token: str):
    resp.set_cookie("access_token", token, httponly=True, secure=True,
                    samesite="none", max_age=604800, path="/")

# ---------------------------------------------------------------- models
class LoginIn(BaseModel):
    email: EmailStr
    password: str

class Plan(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    speed: str
    price: str
    period: str = "/mês"
    features: List[str] = []
    highlighted: bool = False
    active: bool = True
    order: int = 0

class PlanIn(BaseModel):
    name: str
    speed: str
    price: str
    period: str = "/mês"
    features: List[str] = []
    highlighted: bool = False
    active: bool = True
    order: int = 0

class Settings(BaseModel):
    company_name: str = "APL TELECOM"
    whatsapp: str = "5599999999999"
    phone_display: str = "(00) 0000-0000"
    address: str = ""
    primary_color: str = "#002FA7"
    free_minutes: int = 15
    api_base: str = PUBLIC_BASE_URL

class AdConfig(BaseModel):
    title: str = "Internet de verdade pra sua casa"
    subtitle: str = "Fibra ótica de alta velocidade com a APL TELECOM."
    image_url: str = ""
    countdown_seconds: int = 15
    enabled: bool = True

# ---------------------------------------------------------------- defaults / seed
DEFAULT_PLANS = [
    {"name": "Plano Start", "speed": "100 MEGA", "price": "79,90", "period": "/mês",
     "features": ["Wi-Fi grátis", "Instalação sem custo", "Suporte local"], "highlighted": False, "active": True, "order": 1},
    {"name": "Plano Turbo", "speed": "400 MEGA", "price": "99,90", "period": "/mês",
     "features": ["Wi-Fi 5G grátis", "Instalação sem custo", "App de canais incluso", "Suporte 24h"], "highlighted": True, "active": True, "order": 2},
    {"name": "Plano Master", "speed": "700 MEGA", "price": "129,90", "period": "/mês",
     "features": ["Roteador Wi-Fi 6", "Instalação sem custo", "IP fixo opcional", "Suporte prioritário 24h"], "highlighted": False, "active": True, "order": 3},
]

async def seed():
    await db.users.create_index("email", unique=True)
    await db.access_logs.create_index("created_at")
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@apltelecom.com.br")
    admin_pw = os.environ.get("ADMIN_PASSWORD", "apl@2025")
    existing = await db.users.find_one({"email": admin_email})
    if not existing:
        await db.users.insert_one({"email": admin_email, "password_hash": hash_password(admin_pw),
                                   "name": "Administrador", "role": "admin",
                                   "created_at": datetime.now(timezone.utc).isoformat()})
    elif not verify_password(admin_pw, existing["password_hash"]):
        await db.users.update_one({"email": admin_email}, {"$set": {"password_hash": hash_password(admin_pw)}})

    if await db.settings.find_one({"_id": "main"}) is None:
        s = Settings().model_dump()
        s["_id"] = "main"
        await db.settings.insert_one(s)
    if await db.ad.find_one({"_id": "main"}) is None:
        a = AdConfig().model_dump()
        a["_id"] = "main"
        await db.ad.insert_one(a)
    if await db.plans.count_documents({}) == 0:
        for p in DEFAULT_PLANS:
            await db.plans.insert_one(Plan(**p).model_dump())

@app.on_event("startup")
async def on_start():
    await seed()

# ---------------------------------------------------------------- auth routes
@api.post("/auth/login")
async def login(body: LoginIn, response: Response):
    user = await db.users.find_one({"email": body.email.lower()})
    if not user or not verify_password(body.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")
    uid = str(user["_id"])
    token = create_access_token(uid, user["email"])
    set_auth_cookie(response, token)
    return {"id": uid, "email": user["email"], "name": user.get("name"), "token": token}

@api.get("/auth/me")
async def me(user=Depends(get_current_user)):
    return user

@api.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    return {"ok": True}

# ---------------------------------------------------------------- settings/ad helpers
async def get_settings_doc():
    doc = await db.settings.find_one({"_id": "main"}) or {}
    doc.pop("_id", None)
    if not doc:
        doc = Settings().model_dump()
    doc["api_base"] = PUBLIC_BASE_URL or doc.get("api_base", "")
    return doc

async def get_ad_doc():
    doc = await db.ad.find_one({"_id": "main"}) or {}
    doc.pop("_id", None)
    if not doc:
        doc = AdConfig().model_dump()
    return doc

async def get_plans_list():
    plans = await db.plans.find({}, {"_id": 0}).to_list(200)
    return sorted(plans, key=lambda x: x.get("order", 0))

# ---------------------------------------------------------------- admin: plans
@api.get("/admin/plans")
async def admin_plans(user=Depends(get_current_user)):
    return await get_plans_list()

@api.post("/admin/plans")
async def create_plan(body: PlanIn, user=Depends(get_current_user)):
    plan = Plan(**body.model_dump())
    await db.plans.insert_one(plan.model_dump())
    return plan.model_dump()

@api.put("/admin/plans/{plan_id}")
async def update_plan(plan_id: str, body: PlanIn, user=Depends(get_current_user)):
    res = await db.plans.update_one({"id": plan_id}, {"$set": body.model_dump()})
    if res.matched_count == 0:
        raise HTTPException(status_code=404, detail="Plano não encontrado")
    doc = await db.plans.find_one({"id": plan_id}, {"_id": 0})
    return doc

@api.delete("/admin/plans/{plan_id}")
async def delete_plan(plan_id: str, user=Depends(get_current_user)):
    await db.plans.delete_one({"id": plan_id})
    return {"ok": True}

# ---------------------------------------------------------------- admin: settings & ad
@api.get("/admin/settings")
async def admin_get_settings(user=Depends(get_current_user)):
    return await get_settings_doc()

@api.put("/admin/settings")
async def admin_put_settings(body: Settings, user=Depends(get_current_user)):
    data = body.model_dump()
    await db.settings.update_one({"_id": "main"}, {"$set": data}, upsert=True)
    return await get_settings_doc()

@api.get("/admin/ad")
async def admin_get_ad(user=Depends(get_current_user)):
    return await get_ad_doc()

@api.put("/admin/ad")
async def admin_put_ad(body: AdConfig, user=Depends(get_current_user)):
    await db.ad.update_one({"_id": "main"}, {"$set": body.model_dump()}, upsert=True)
    return await get_ad_doc()

# ---------------------------------------------------------------- admin: stats
@api.get("/admin/stats")
async def admin_stats(user=Depends(get_current_user)):
    now = datetime.now(timezone.utc)
    start_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    total = await db.access_logs.count_documents({})
    granted = await db.access_logs.count_documents({"event": "free_granted"})
    today = await db.access_logs.count_documents({"created_at": {"$gte": start_today.isoformat()}})
    unique = len(await db.access_logs.distinct("mac"))
    # last 7 days series (granted)
    series = []
    for i in range(6, -1, -1):
        day = (start_today - timedelta(days=i))
        nxt = day + timedelta(days=1)
        c = await db.access_logs.count_documents({
            "event": "free_granted",
            "created_at": {"$gte": day.isoformat(), "$lt": nxt.isoformat()}
        })
        series.append({"day": day.strftime("%d/%m"), "acessos": c})
    return {"total": total, "granted": granted, "today": today, "unique_devices": unique, "series": series}

@api.get("/admin/access-logs")
async def admin_logs(limit: int = 50, user=Depends(get_current_user)):
    logs = await db.access_logs.find({}, {"_id": 0}).sort("created_at", -1).to_list(limit)
    return logs

# ---------------------------------------------------------------- admin: mikrotik files
@api.get("/admin/mikrotik/preview")
async def mikrotik_preview(user=Depends(get_current_user)):
    settings = await get_settings_doc()
    plans = await get_plans_list()
    ad = await get_ad_doc()
    html = mikrotik_gen.build_login(settings, plans, ad, preview=True)
    return HTMLResponse(content=html)

@api.get("/admin/mikrotik/download")
async def mikrotik_download(user=Depends(get_current_user)):
    settings = await get_settings_doc()
    plans = await get_plans_list()
    ad = await get_ad_doc()
    files = mikrotik_gen.build_all(settings, plans, ad, preview=False)
    files["LEIA-ME.txt"] = README_TXT.format(minutes=settings.get("free_minutes", 15))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=apl-telecom-hotspot.zip"})

# ---------------------------------------------------------------- public (MikroTik / offline safe)
@api.get("/public/config")
async def public_config():
    return {"settings": await get_settings_doc(), "plans": await get_plans_list(), "ad": await get_ad_doc()}

@api.post("/public/access")
async def public_access(request: Request):
    try:
        raw = await request.body()
        data = json.loads(raw.decode() or "{}")
    except Exception:
        data = {}
    doc = {
        "id": str(uuid.uuid4()),
        "mac": str(data.get("mac", ""))[:64],
        "event": str(data.get("event", "portal_open"))[:32],
        "ip": request.client.host if request.client else "",
        "user_agent": request.headers.get("user-agent", "")[:256],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await db.access_logs.insert_one(doc)
    return {"ok": True}

README_TXT = """APL TELECOM - Hotspot MikroTik
=================================

Este pacote contem as paginas do seu portal Wi-Fi gratuito.

Arquivos:
- login.html   -> pagina inicial (anuncio + botao de {minutes} min gratis)
- alogin.html  -> pagina apos autenticar
- status.html  -> pagina de status (tempo restante)
- logout.html  -> pagina de desconexao
- error.html   -> pagina de erro

COMO INSTALAR
-------------
1) Abra o Winbox e conecte no seu MikroTik.
2) Va em Files. Entre na pasta "hotspot" (ou "flash/hotspot").
3) Arraste TODOS os arquivos .html deste pacote para dentro, substituindo os existentes.

CONFIGURAR O TEMPO GRATIS (TRIAL de {minutes} minutos)
-------------------------------------------------------
No terminal do MikroTik (New Terminal), rode:

  /ip hotspot profile
  set [find] login-by=cookie,http-chap,trial trial-uptime-limit=00:{minutes}:00 trial-uptime-reset=1d trial-user-profile=default

Isso libera {minutes} minutos por dispositivo e reseta a cada 24h.

ESTATISTICAS (opcional)
-----------------------
Para registrar acessos no painel, adicione o dominio do painel no walled-garden:

  /ip hotspot walled-garden
  add dst-host=*.preview.emergentagent.com action=allow

Pronto! Seus clientes verao os planos e ganharao internet gratis apos o anuncio.
"""

# ---------------------------------------------------------------- wire up
app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ.get("FRONTEND_URL", "http://localhost:3000"), "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown():
    client.close()
