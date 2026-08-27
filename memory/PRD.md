# PRD — APL TELECOM · Hotspot MikroTik

## Problem statement
"preciso um hotspot para divulgar planos de internet na rede wifi free mikrotik com 15 minutos gratis de navegacao"

## Decisões do usuário
- Entregar páginas HTML do hotspot para subir no MikroTik
- Fluxo grátis: cliente vê um anúncio com cronômetro antes de liberar 15 min
- Vitrine de planos (botão WhatsApp, sem pagamento online)
- Painel admin para cadastrar/editar planos e ver estatísticas
- Marca: APL TELECOM

## Arquitetura
- Backend: FastAPI + MongoDB (motor). Auth JWT em cookie httpOnly (mesmo domínio).
- Frontend: React (CRA/craco) + Tailwind + Recharts + sonner + lucide.
- Gerador: `mikrotik_gen.py` produz HTML autocontido (offline-safe) com planos/anúncio embutidos; download em .zip.

## Implementado (2026-06)
- Login admin (seed: admin@apltelecom.com.br / apl@2025)
- Dashboard: visão geral (cards + gráfico 7 dias), acessos recentes
- CRUD de planos (velocidade, preço, período, benefícios, destaque, ativo, ordem)
- Config de anúncio (título, subtítulo, imagem, cronômetro, ativar) com prévia
- Configurações (nome, WhatsApp, telefone, minutos grátis, cor, endereço)
- Página MikroTik: prévia ao vivo + download .zip (login/alogin/status/logout/error + LEIA-ME) + instruções de instalação e comando trial de 15 min
- Endpoints públicos: GET /api/public/config, POST /api/public/access (log de acesso)
- Fluxo hotspot: anúncio com countdown → login trial MikroTik (username T-<mac>)
- Testado: 19/19 backend, 100% frontend e2e

## Backlog / próximos
- P1: QR Code / cartão de divulgação dos planos para impressão
- P1: Exportar relatório de acessos (CSV)
- P2: Upload de logo/imagem do anúncio (object storage) em vez de URL
- P2: Múltiplos anúncios em rotação
- P2: Brute-force lockout no login (segurança)
