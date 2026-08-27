import { useEffect, useState } from "react";
import api from "@/lib/api";
import { Users, Zap, CalendarDays, Smartphone } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";

function Stat({ icon: Icon, label, value, tone }) {
  return (
    <div className="card p-5 fade-up" data-testid={`stat-${label}`}>
      <div className={`h-11 w-11 rounded-xl grid place-items-center mb-4 ${tone}`}>
        <Icon className="h-5 w-5" />
      </div>
      <div className="text-3xl font-display font-black">{value}</div>
      <div className="text-sm text-[var(--muted)] mt-1">{label}</div>
    </div>
  );
}

export default function Overview() {
  const [stats, setStats] = useState(null);
  const [logs, setLogs] = useState([]);

  useEffect(() => {
    api.get("/admin/stats").then((r) => setStats(r.data)).catch(() => {});
    api.get("/admin/access-logs?limit=8").then((r) => setLogs(r.data)).catch(() => {});
  }, []);

  return (
    <div>
      <h1 className="font-display text-3xl font-black">Visão geral</h1>
      <p className="text-[var(--muted)] mt-1 mb-7">Acessos ao seu Wi-Fi gratuito APL TELECOM.</p>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <Stat icon={Zap} label="Acessos liberados" value={stats?.granted ?? "—"} tone="bg-blue-50 text-[var(--brand)]" />
        <Stat icon={CalendarDays} label="Acessos hoje" value={stats?.today ?? "—"} tone="bg-amber-50 text-amber-600" />
        <Stat icon={Smartphone} label="Dispositivos únicos" value={stats?.unique_devices ?? "—"} tone="bg-emerald-50 text-emerald-600" />
        <Stat icon={Users} label="Aberturas do portal" value={stats?.total ?? "—"} tone="bg-slate-100 text-slate-700" />
      </div>

      <div className="card p-6 mt-6 fade-up">
        <h3 className="font-display font-bold text-lg mb-4">Acessos liberados (últimos 7 dias)</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={stats?.series || []}>
              <defs>
                <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#002FA7" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="#002FA7" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" vertical={false} />
              <XAxis dataKey="day" tick={{ fontSize: 12, fill: "#64748B" }} axisLine={false} tickLine={false} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12, fill: "#64748B" }} axisLine={false} tickLine={false} width={28} />
              <Tooltip contentStyle={{ borderRadius: 12, border: "1px solid #e2e8f0" }} />
              <Area type="monotone" dataKey="acessos" stroke="#002FA7" strokeWidth={2.5} fill="url(#g)" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card p-6 mt-6 fade-up">
        <h3 className="font-display font-bold text-lg mb-4">Acessos recentes</h3>
        {logs.length === 0 ? (
          <p className="text-[var(--muted)] text-sm">Nenhum acesso registrado ainda. Os acessos aparecem aqui quando o domínio do painel estiver no walled-garden do MikroTik.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {logs.map((l) => (
              <div key={l.id} className="flex items-center justify-between py-3">
                <div>
                  <div className="font-mono text-sm">{l.mac || "—"}</div>
                  <div className="text-xs text-[var(--muted)]">{l.event === "free_granted" ? "Internet liberada" : "Abriu o portal"}</div>
                </div>
                <div className="text-xs text-[var(--muted)]">{new Date(l.created_at).toLocaleString("pt-BR")}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
