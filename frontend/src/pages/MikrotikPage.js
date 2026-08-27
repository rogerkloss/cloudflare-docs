import { useState } from "react";
import { API } from "@/lib/api";
import { Download, Smartphone, Terminal, ShieldCheck, RefreshCw } from "lucide-react";

const trialCmd = `/ip hotspot profile
set [find] login-by=cookie,http-chap,trial \\
  trial-uptime-limit=00:15:00 \\
  trial-uptime-reset=1d \\
  trial-user-profile=default`;

const wgCmd = `/ip hotspot walled-garden
add dst-host=*.preview.emergentagent.com action=allow`;

function Step({ n, icon: Icon, title, children }) {
  return (
    <div className="flex gap-4">
      <div className="flex-none h-10 w-10 rounded-xl bg-[var(--brand)] text-white grid place-items-center font-black font-display">{n}</div>
      <div className="pb-6">
        <h4 className="font-display font-bold flex items-center gap-2"><Icon className="h-4 w-4 text-[var(--brand)]" />{title}</h4>
        <div className="text-sm text-slate-600 mt-1 leading-relaxed">{children}</div>
      </div>
    </div>
  );
}

export default function MikrotikPage() {
  const [key, setKey] = useState(0);

  return (
    <div>
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="font-display text-3xl font-black">Páginas MikroTik</h1>
          <p className="text-[var(--muted)] mt-1">Baixe as páginas do hotspot com seus planos e anúncio já configurados.</p>
        </div>
        <a href={`${API}/admin/mikrotik/download`} data-testid="download-btn"
          className="h-11 px-5 rounded-xl bg-[var(--brand)] text-white font-bold hover:bg-[var(--brand-dark)] transition flex items-center gap-2">
          <Download className="h-4 w-4" /> Baixar páginas (.zip)
        </a>
      </div>

      <div className="grid lg:grid-cols-2 gap-6 mt-7">
        {/* preview */}
        <div className="card p-4">
          <div className="flex items-center justify-between mb-3 px-2">
            <div className="text-xs font-bold text-[var(--muted)] tracking-widest">PRÉVIA DO PORTAL (login.html)</div>
            <button onClick={() => setKey((k) => k + 1)} className="text-[var(--brand)] hover:bg-blue-50 p-1.5 rounded-lg" title="Atualizar">
              <RefreshCw className="h-4 w-4" />
            </button>
          </div>
          <div className="rounded-2xl overflow-hidden border border-slate-200 bg-slate-100" style={{ height: 560 }}>
            <iframe
              key={key}
              title="preview"
              data-testid="mikrotik-preview"
              src={`${API}/admin/mikrotik/preview`}
              className="w-full h-full"
              style={{ border: 0 }}
            />
          </div>
        </div>

        {/* instructions */}
        <div>
          <div className="card p-6">
            <h3 className="font-display font-bold text-lg mb-5">Como instalar no seu MikroTik</h3>
            <Step n="1" icon={Download} title="Baixe o pacote">
              Clique em <b>Baixar páginas (.zip)</b> acima. O arquivo já vem com seus planos, cores e anúncio.
            </Step>
            <Step n="2" icon={Smartphone} title="Envie para o roteador">
              No Winbox, abra <b>Files</b> → pasta <b>hotspot</b> e arraste todos os arquivos <b>.html</b>, substituindo os existentes.
            </Step>
            <Step n="3" icon={Terminal} title="Ative os 15 minutos grátis">
              Abra <b>New Terminal</b> e cole:
              <pre className="mt-2 bg-slate-900 text-slate-100 text-xs rounded-xl p-4 overflow-auto whitespace-pre-wrap">{trialCmd}</pre>
            </Step>
            <Step n="4" icon={ShieldCheck} title="(Opcional) Registrar estatísticas">
              Para ver os acessos neste painel, libere o domínio no walled-garden:
              <pre className="mt-2 bg-slate-900 text-slate-100 text-xs rounded-xl p-4 overflow-auto whitespace-pre-wrap">{wgCmd}</pre>
            </Step>
          </div>
        </div>
      </div>
    </div>
  );
}
