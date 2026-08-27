import { useEffect, useState } from "react";
import api from "@/lib/api";
import { toast } from "sonner";
import { Loader2 } from "lucide-react";

export default function SettingsPage() {
  const [s, setS] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => { api.get("/admin/settings").then((r) => setS(r.data)); }, []);

  const save = async () => {
    setSaving(true);
    try {
      await api.put("/admin/settings", { ...s, free_minutes: Number(s.free_minutes) || 15 });
      toast.success("Configurações salvas!");
    } catch (e) { toast.error("Erro ao salvar."); }
    finally { setSaving(false); }
  };

  if (!s) return <div className="flex justify-center mt-10"><Loader2 className="h-6 w-6 animate-spin text-[var(--brand)]" /></div>;

  const field = "w-full h-11 px-4 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition";

  return (
    <div>
      <h1 className="font-display text-3xl font-black">Configurações</h1>
      <p className="text-[var(--muted)] mt-1 mb-7">Dados do provedor e do portal Wi-Fi.</p>

      <div className="card p-6 grid sm:grid-cols-2 gap-4 max-w-2xl">
        <div className="sm:col-span-2">
          <label className="text-sm font-semibold">Nome do provedor</label>
          <input data-testid="set-company" className={field + " mt-1"} value={s.company_name} onChange={(e) => setS({ ...s, company_name: e.target.value })} />
        </div>
        <div>
          <label className="text-sm font-semibold">WhatsApp (só números, com DDD)</label>
          <input data-testid="set-whatsapp" className={field + " mt-1"} value={s.whatsapp} onChange={(e) => setS({ ...s, whatsapp: e.target.value })} placeholder="5599999999999" />
        </div>
        <div>
          <label className="text-sm font-semibold">Telefone (exibição)</label>
          <input className={field + " mt-1"} value={s.phone_display} onChange={(e) => setS({ ...s, phone_display: e.target.value })} placeholder="(99) 99999-9999" />
        </div>
        <div>
          <label className="text-sm font-semibold">Minutos grátis</label>
          <input type="number" data-testid="set-minutes" className={field + " mt-1"} value={s.free_minutes} onChange={(e) => setS({ ...s, free_minutes: e.target.value })} />
        </div>
        <div>
          <label className="text-sm font-semibold">Cor principal</label>
          <div className="flex gap-2 mt-1">
            <input type="color" className="h-11 w-14 rounded-xl border border-slate-200 p-1" value={s.primary_color} onChange={(e) => setS({ ...s, primary_color: e.target.value })} />
            <input className={field} value={s.primary_color} onChange={(e) => setS({ ...s, primary_color: e.target.value })} />
          </div>
        </div>
        <div className="sm:col-span-2">
          <label className="text-sm font-semibold">Endereço (opcional)</label>
          <input className={field + " mt-1"} value={s.address} onChange={(e) => setS({ ...s, address: e.target.value })} />
        </div>
        <div className="sm:col-span-2">
          <button data-testid="set-save-btn" onClick={save} disabled={saving}
            className="h-12 px-8 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center justify-center gap-2 disabled:opacity-60">
            {saving && <Loader2 className="h-4 w-4 animate-spin" />} Salvar configurações
          </button>
        </div>
      </div>
    </div>
  );
}
