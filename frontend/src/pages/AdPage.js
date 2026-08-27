import { useEffect, useState } from "react";
import api from "@/lib/api";
import { toast } from "sonner";
import { Loader2, Megaphone, Clock } from "lucide-react";

export default function AdPage() {
  const [ad, setAd] = useState(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => { api.get("/admin/ad").then((r) => setAd(r.data)); }, []);

  const save = async () => {
    setSaving(true);
    try {
      await api.put("/admin/ad", { ...ad, countdown_seconds: Number(ad.countdown_seconds) || 15 });
      toast.success("Anúncio atualizado!");
    } catch (e) { toast.error("Erro ao salvar."); }
    finally { setSaving(false); }
  };

  if (!ad) return <div className="flex justify-center mt-10"><Loader2 className="h-6 w-6 animate-spin text-[var(--brand)]" /></div>;

  const field = "w-full h-11 px-4 rounded-xl border border-slate-200 focus:border-[var(--brand)] focus:ring-2 focus:ring-[var(--brand)]/15 outline-none transition";

  return (
    <div>
      <h1 className="font-display text-3xl font-black">Anúncio</h1>
      <p className="text-[var(--muted)] mt-1 mb-7">O cliente vê este anúncio com um cronômetro antes de liberar a internet grátis.</p>

      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card p-6 space-y-4">
          <label className="flex items-center gap-3 cursor-pointer">
            <input type="checkbox" data-testid="ad-enabled" checked={ad.enabled} onChange={(e) => setAd({ ...ad, enabled: e.target.checked })} className="h-5 w-5 accent-[var(--brand)]" />
            <span className="font-semibold">Exibir anúncio antes de liberar</span>
          </label>

          <div>
            <label className="text-sm font-semibold">Título</label>
            <input data-testid="ad-title-input" className={field + " mt-1"} value={ad.title} onChange={(e) => setAd({ ...ad, title: e.target.value })} />
          </div>
          <div>
            <label className="text-sm font-semibold">Subtítulo</label>
            <input data-testid="ad-subtitle-input" className={field + " mt-1"} value={ad.subtitle} onChange={(e) => setAd({ ...ad, subtitle: e.target.value })} />
          </div>
          <div>
            <label className="text-sm font-semibold">URL da imagem (opcional)</label>
            <input className={field + " mt-1"} value={ad.image_url} onChange={(e) => setAd({ ...ad, image_url: e.target.value })} placeholder="https://..." />
            <p className="text-xs text-[var(--muted)] mt-1">A imagem só carrega se o domínio estiver no walled-garden. Se não carregar, o banner de texto é exibido.</p>
          </div>
          <div>
            <label className="text-sm font-semibold flex items-center gap-1"><Clock className="h-4 w-4" /> Duração do cronômetro (segundos)</label>
            <input type="number" data-testid="ad-countdown-input" className={field + " mt-1"} value={ad.countdown_seconds} onChange={(e) => setAd({ ...ad, countdown_seconds: e.target.value })} />
          </div>

          <button data-testid="ad-save-btn" onClick={save} disabled={saving}
            className="w-full h-12 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center justify-center gap-2 disabled:opacity-60">
            {saving && <Loader2 className="h-4 w-4 animate-spin" />} Salvar anúncio
          </button>
        </div>

        {/* preview */}
        <div className="card p-6">
          <div className="text-xs font-bold text-[var(--muted)] tracking-widest mb-3">PRÉVIA</div>
          <div className="rounded-2xl overflow-hidden shadow-lg border border-slate-100">
            <div className="p-6 text-white text-center" style={{ background: "linear-gradient(135deg,#002FA7,#0a1a6b)" }}>
              <div className="text-[11px] font-bold tracking-[3px] opacity-70">PUBLICIDADE · APL TELECOM</div>
              <div className="font-display text-2xl font-black mt-2">{ad.title || "Título do anúncio"}</div>
              <div className="opacity-90 text-sm mt-1">{ad.subtitle}</div>
            </div>
            {ad.image_url ? (
              <img src={ad.image_url} alt="" className="w-full h-40 object-cover" onError={(e) => (e.target.style.display = "none")} />
            ) : null}
            <div className="p-6 text-center">
              <div className="h-20 w-20 mx-auto rounded-full grid place-items-center text-2xl font-black text-[var(--brand)] border-[6px] border-slate-200 border-t-[var(--brand)]">
                {ad.countdown_seconds}
              </div>
              <div className="text-sm text-[var(--muted)] my-4">Aguarde o anúncio para liberar sua internet...</div>
              <div className="h-12 rounded-xl bg-slate-300 text-slate-500 font-black grid place-items-center">⏳ AGUARDE...</div>
            </div>
          </div>
          <p className="text-xs text-[var(--muted)] mt-4 flex gap-2"><Megaphone className="h-4 w-4 flex-none" /> Após o cronômetro, o botão vira "LIBERAR MINHA INTERNET".</p>
        </div>
      </div>
    </div>
  );
}
