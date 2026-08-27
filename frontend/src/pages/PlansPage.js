import { useEffect, useState } from "react";
import api from "@/lib/api";
import { toast } from "sonner";
import { Plus, Pencil, Trash2, Star, X, GripVertical, Loader2 } from "lucide-react";

const empty = { name: "", speed: "", price: "", period: "/mês", features: [], highlighted: false, active: true, order: 0 };

function PlanModal({ plan, onClose, onSaved }) {
  const [form, setForm] = useState(plan || empty);
  const [featText, setFeatText] = useState((plan?.features || []).join("\n"));
  const [saving, setSaving] = useState(false);
  const editing = !!plan?.id;

  const save = async () => {
    if (!form.name || !form.speed || !form.price) {
      toast.error("Preencha nome, velocidade e preço.");
      return;
    }
    setSaving(true);
    const payload = {
      ...form,
      features: featText.split("\n").map((s) => s.trim()).filter(Boolean),
      order: Number(form.order) || 0,
    };
    try {
      if (editing) await api.put(`/admin/plans/${plan.id}`, payload);
      else await api.post("/admin/plans", payload);
      toast.success(editing ? "Plano atualizado!" : "Plano criado!");
      onSaved();
      onClose();
    } catch (e) {
      toast.error("Erro ao salvar plano.");
    } finally {
      setSaving(false);
    }
  };

  const field = "w-full h-11 px-4 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition";

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-6">
      <div className="absolute inset-0 bg-black/50" onClick={onClose} />
      <div className="relative bg-white w-full sm:max-w-lg rounded-t-3xl sm:rounded-2xl p-6 max-h-[92vh] overflow-auto fade-up" data-testid="plan-modal">
        <div className="flex items-center justify-between mb-5">
          <h3 className="font-display text-xl font-black">{editing ? "Editar plano" : "Novo plano"}</h3>
          <button onClick={onClose} className="p-2 hover:bg-slate-100 rounded-lg"><X className="h-5 w-5" /></button>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div className="col-span-2">
            <label className="text-sm font-semibold">Nome do plano</label>
            <input data-testid="plan-name-input" className={field + " mt-1"} value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} placeholder="Plano Turbo" />
          </div>
          <div>
            <label className="text-sm font-semibold">Velocidade</label>
            <input data-testid="plan-speed-input" className={field + " mt-1"} value={form.speed} onChange={(e) => setForm({ ...form, speed: e.target.value })} placeholder="400 MEGA" />
          </div>
          <div>
            <label className="text-sm font-semibold">Ordem</label>
            <input type="number" className={field + " mt-1"} value={form.order} onChange={(e) => setForm({ ...form, order: e.target.value })} />
          </div>
          <div>
            <label className="text-sm font-semibold">Preço (R$)</label>
            <input data-testid="plan-price-input" className={field + " mt-1"} value={form.price} onChange={(e) => setForm({ ...form, price: e.target.value })} placeholder="99,90" />
          </div>
          <div>
            <label className="text-sm font-semibold">Período</label>
            <input className={field + " mt-1"} value={form.period} onChange={(e) => setForm({ ...form, period: e.target.value })} placeholder="/mês" />
          </div>
          <div className="col-span-2">
            <label className="text-sm font-semibold">Benefícios (um por linha)</label>
            <textarea data-testid="plan-features-input" rows={4} className="w-full mt-1 p-3 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition resize-none"
              value={featText} onChange={(e) => setFeatText(e.target.value)} placeholder={"Wi-Fi grátis\nInstalação sem custo"} />
          </div>
          <label className="flex items-center gap-2 text-sm font-semibold cursor-pointer">
            <input type="checkbox" checked={form.highlighted} onChange={(e) => setForm({ ...form, highlighted: e.target.checked })} className="h-4 w-4 accent-[var(--brand)]" />
            Destacar (mais vendido)
          </label>
          <label className="flex items-center gap-2 text-sm font-semibold cursor-pointer">
            <input type="checkbox" checked={form.active} onChange={(e) => setForm({ ...form, active: e.target.checked })} className="h-4 w-4 accent-[var(--brand)]" />
            Ativo (visível)
          </label>
        </div>

        <button data-testid="plan-save-btn" onClick={save} disabled={saving}
          className="w-full h-12 mt-6 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center justify-center gap-2 disabled:opacity-60">
          {saving && <Loader2 className="h-4 w-4 animate-spin" />} Salvar plano
        </button>
      </div>
    </div>
  );
}

export default function PlansPage() {
  const [plans, setPlans] = useState([]);
  const [modal, setModal] = useState(null); // null | 'new' | plan
  const [loading, setLoading] = useState(true);

  const load = () => api.get("/admin/plans").then((r) => setPlans(r.data)).finally(() => setLoading(false));
  useEffect(() => { load(); }, []);

  const del = async (id) => {
    if (!window.confirm("Excluir este plano?")) return;
    await api.delete(`/admin/plans/${id}`);
    toast.success("Plano excluído.");
    load();
  };

  return (
    <div>
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-3xl font-black">Planos</h1>
          <p className="text-[var(--muted)] mt-1">Estes planos aparecem no portal Wi-Fi dos clientes.</p>
        </div>
        <button data-testid="add-plan-btn" onClick={() => setModal("new")}
          className="h-11 px-5 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center gap-2">
          <Plus className="h-4 w-4" /> Novo plano
        </button>
      </div>

      {loading ? (
        <div className="mt-10 flex justify-center"><Loader2 className="h-6 w-6 animate-spin text-[var(--brand)]" /></div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-7">
          {plans.map((p) => (
            <div key={p.id} data-testid={`plan-card-${p.id}`}
              className={`card p-5 relative fade-up ${p.highlighted ? "ring-2 ring-[var(--brand)]" : ""} ${!p.active ? "opacity-55" : ""}`}>
              {p.highlighted && (
                <span className="absolute -top-2.5 left-5 bg-[var(--amber)] text-[#3a2500] text-[11px] font-black tracking-wide px-3 py-1 rounded-full flex items-center gap-1">
                  <Star className="h-3 w-3 fill-current" /> MAIS VENDIDO
                </span>
              )}
              <div className="flex items-center gap-1 text-[var(--muted)] text-xs mb-2">
                <GripVertical className="h-3.5 w-3.5" /> Ordem {p.order}{!p.active && " · oculto"}
              </div>
              <div className="text-3xl font-display font-black text-[var(--brand)]">{p.speed}</div>
              <div className="text-xs font-bold text-[var(--muted)] uppercase tracking-wide">{p.name}</div>
              <div className="text-2xl font-display font-black mt-3">
                <span className="text-sm align-super text-[var(--muted)]">R$</span> {p.price}
                <span className="text-sm font-semibold text-[var(--muted)]"> {p.period}</span>
              </div>
              <ul className="mt-3 space-y-1.5">
                {p.features.map((f, i) => (
                  <li key={i} className="text-sm text-slate-600 flex gap-2"><span className="text-emerald-500 font-bold">✓</span>{f}</li>
                ))}
              </ul>
              <div className="flex gap-2 mt-5">
                <button data-testid={`edit-plan-${p.id}`} onClick={() => setModal(p)}
                  className="flex-1 h-10 rounded-xl border border-slate-200 font-semibold text-sm hover:bg-slate-50 flex items-center justify-center gap-1.5">
                  <Pencil className="h-4 w-4" /> Editar
                </button>
                <button data-testid={`delete-plan-${p.id}`} onClick={() => del(p.id)}
                  className="h-10 w-10 rounded-xl border border-red-200 text-red-600 hover:bg-red-50 grid place-items-center">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {modal && <PlanModal plan={modal === "new" ? null : modal} onClose={() => setModal(null)} onSaved={load} />}
    </div>
  );
}
