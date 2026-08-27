import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { Wifi, Lock, Mail, Loader2 } from "lucide-react";
import { toast } from "sonner";

function formatErr(detail) {
  if (!detail) return "Não foi possível entrar. Tente novamente.";
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) return detail.map((e) => e?.msg || "").join(" ");
  return String(detail);
}

export default function Login() {
  const { login } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("admin@apltelecom.com.br");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
      toast.success("Bem-vindo de volta!");
      nav("/");
    } catch (err) {
      toast.error(formatErr(err.response?.data?.detail));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-2 bg-white">
      {/* left brand panel */}
      <div className="relative hidden lg:flex flex-col justify-between p-14 overflow-hidden"
           style={{ background: "linear-gradient(150deg,#002FA7,#001444)" }}>
        <div className="absolute -right-24 -top-24 h-96 w-96 rounded-full bg-white/10" />
        <div className="absolute right-10 bottom-10 h-64 w-64 rounded-full bg-white/5" />
        <div className="relative flex items-center gap-3 text-white">
          <div className="h-12 w-12 rounded-xl bg-white text-[var(--brand)] grid place-items-center font-black text-2xl font-display">A</div>
          <div>
            <div className="font-display font-extrabold text-xl leading-none">APL TELECOM</div>
            <div className="text-white/60 text-[11px] tracking-[3px] mt-1">PROVEDOR DE INTERNET</div>
          </div>
        </div>
        <div className="relative text-white">
          <Wifi className="h-10 w-10 mb-6 opacity-80" />
          <h1 className="font-display text-4xl font-black leading-tight">
            Painel do<br />Hotspot Wi-Fi
          </h1>
          <p className="text-white/70 mt-4 max-w-sm leading-relaxed">
            Gerencie seus planos, configure o anúncio e acompanhe os acessos do seu Wi-Fi gratuito MikroTik.
          </p>
        </div>
        <div className="relative text-white/50 text-sm">© {new Date().getFullYear()} APL TELECOM</div>
      </div>

      {/* right form */}
      <div className="flex items-center justify-center p-6 sm:p-10">
        <form onSubmit={submit} className="w-full max-w-sm fade-up" data-testid="login-form">
          <div className="lg:hidden flex items-center gap-3 mb-10">
            <div className="h-11 w-11 rounded-xl bg-[var(--brand)] text-white grid place-items-center font-black text-xl font-display">A</div>
            <div className="font-display font-extrabold text-lg">APL TELECOM</div>
          </div>
          <h2 className="font-display text-3xl font-black">Entrar no painel</h2>
          <p className="text-[var(--muted)] mt-2 mb-8">Acesse com sua conta de administrador.</p>

          <label className="block text-sm font-semibold mb-2">E-mail</label>
          <div className="relative mb-5">
            <Mail className="h-4 w-4 absolute left-3.5 top-3.5 text-slate-400" />
            <input
              data-testid="login-email"
              type="email" value={email} onChange={(e) => setEmail(e.target.value)}
              className="w-full h-12 pl-10 pr-4 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition"
              placeholder="voce@apltelecom.com.br" required
            />
          </div>

          <label className="block text-sm font-semibold mb-2">Senha</label>
          <div className="relative mb-8">
            <Lock className="h-4 w-4 absolute left-3.5 top-3.5 text-slate-400" />
            <input
              data-testid="login-password"
              type="password" value={password} onChange={(e) => setPassword(e.target.value)}
              className="w-full h-12 pl-10 pr-4 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition"
              placeholder="••••••••" required
            />
          </div>

          <button
            data-testid="login-submit"
            disabled={loading}
            className="w-full h-12 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center justify-center gap-2 disabled:opacity-60"
          >
            {loading && <Loader2 className="h-4 w-4 animate-spin" />}
            {loading ? "Entrando..." : "Entrar"}
          </button>
        </form>
      </div>
    </div>
  );
}
