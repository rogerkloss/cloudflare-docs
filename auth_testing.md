# Auth Testing — APL TELECOM Hotspot

JWT in httpOnly cookie `access_token`. Frontend + backend are same-origin.

## API
```
API=https://mikrotik-connect-7.preview.emergentagent.com
curl -c c.txt -X POST $API/api/auth/login -H "Content-Type: application/json" \
  -d '{"email":"admin@apltelecom.com.br","password":"apl@2025"}'
curl -b c.txt $API/api/auth/me
```
Login returns the user + sets `access_token` cookie. `/me` returns same user via cookie.

## Admin credentials
- admin@apltelecom.com.br / apl@2025
