import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { LayoutDashboard, Package, Megaphone, Settings, Router, LogOut, Wifi } from "lucide-react";
import { useState } from "react";

const links = [
  { to: "/", label: "Visão geral", icon: LayoutDashboard, end: true },
  { to: "/planos", label: "Planos", icon: Package },
  { to: "/anuncio", label: "Anúncio", icon: Megaphone },
  { to: "/mikrotik", label: "Páginas MikroTik", icon: Router },
  { to: "/configuracoes", label: "Configurações", icon: Settings },
];

export default function DashboardLayout() {
  const { logout, user } = useAuth();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);

  const doLogout = async () => {
    await logout();
    nav("/login");
  };

  const SidebarInner = () => (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-3 px-6 h-[68px] border-b border-slate-100">
        <div className="h-10 w-10 rounded-xl bg-[var(--brand)] text-white grid place-items-center font-black text-lg font-display">A</div>
        <div>
          <div className="font-display font-extrabold leading-none">APL TELECOM</div>
          <div className="text-[10px] tracking-[2px] text-[var(--muted)] mt-0.5">HOTSPOT ADMIN</div>
        </div>
      </div>
      <nav className="flex-1 p-4 space-y-1">
        {links.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            end={l.end}
            onClick={() => setOpen(false)}
            data-testid={`nav-${l.to === "/" ? "overview" : l.to.slice(1)}`}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold transition ${
                isActive ? "bg-[var(--brand)] text-white shadow-lg shadow-[var(--brand)]/25" : "text-slate-600 hover:bg-slate-100"
              }`
            }
          >
            <l.icon className="h-[18px] w-[18px]" />
            {l.label}
          </NavLink>
        ))}
      </nav>
      <div className="p-4 border-t border-slate-100">
        <div className="px-3 mb-3">
          <div className="text-xs text-[var(--muted)]">Conectado como</div>
          <div className="text-sm font-semibold truncate">{user?.email}</div>
        </div>
        <button
          onClick={doLogout}
          data-testid="logout-btn"
          className="w-full flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold text-red-600 hover:bg-red-50 transition"
        >
          <LogOut className="h-4 w-4" /> Sair
        </button>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen flex bg-[var(--bg)]">
      {/* desktop sidebar */}
      <aside className="hidden lg:block w-64 bg-white border-r border-slate-200 fixed inset-y-0">
        <SidebarInner />
      </aside>

      {/* mobile drawer */}
      {open && (
        <div className="lg:hidden fixed inset-0 z-40">
          <div className="absolute inset-0 bg-black/40" onClick={() => setOpen(false)} />
          <aside className="absolute inset-y-0 left-0 w-64 bg-white"><SidebarInner /></aside>
        </div>
      )}

      <div className="flex-1 lg:ml-64">
        <header className="lg:hidden h-14 bg-white border-b border-slate-200 flex items-center px-4 gap-3 sticky top-0 z-30">
          <button onClick={() => setOpen(true)} className="p-2 -ml-2" data-testid="menu-toggle">
            <Wifi className="h-5 w-5 text-[var(--brand)]" />
          </button>
          <span className="font-display font-extrabold">APL TELECOM</span>
        </header>
        <main className="p-5 sm:p-8 max-w-6xl mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
