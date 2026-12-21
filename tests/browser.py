"""Exercise the page without sending an extrato to an external service."""
import os
import json
import shutil
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from playwright.sync_api import expect, sync_playwright

# Texto sem o contraste mínimo do WCAG AA (4,5:1; 3:1 para texto grande), medido nos estilos calculados.
CONTRAST_SCAN = r"""() => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p[3] === undefined ? 1 : p[3]}; };
  const over = (f, b) => ({r: f.r * f.a + b.r * (1 - f.a), g: f.g * f.a + b.g * (1 - f.a), b: f.b * f.a + b.b * (1 - f.a), a: 1});
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c.r) + .7152 * f(c.g) + .0722 * f(c.b); };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const background = el => {
    const layers = [];
    for (let e = el; e; e = e.parentElement) {
      const s = getComputedStyle(e);
      if (s.backgroundImage !== "none") return null;
      const c = parse(s.backgroundColor);
      if (c && c.a > 0) layers.push(c);
      if (c && c.a >= 1) break;
    }
    let acc = {r: 255, g: 255, b: 255, a: 1};
    const page = parse(getComputedStyle(document.documentElement).backgroundColor);
    if (page && page.a > 0) acc = over(page, acc);
    for (let i = layers.length - 1; i >= 0; i--) acc = over(layers[i], acc);
    return acc;
  };
  const low = [];
  for (const el of document.querySelectorAll("body *")) {
    const s = getComputedStyle(el);
    const box = el.getBoundingClientRect();
    if (s.display === "none" || s.visibility === "hidden" || el.closest("[hidden]") || el.tagName === "OPTION") continue;
    if (box.width < 1 || box.height < 1 || box.right <= 0 || box.bottom <= 0) continue;
    if (![...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) continue;
    const bg = background(el), fg = parse(s.color);
    if (!bg || !fg) continue;
    const size = parseFloat(s.fontSize), large = size >= 24 || (size >= 18.66 && parseInt(s.fontWeight) >= 700);
    const value = ratio(over(fg, bg), bg);
    if (value < (large ? 3 : 4.5)) low.push(`${el.tagName.toLowerCase()}${el.id ? "#" + el.id : ""} "${el.textContent.trim().slice(0, 24)}" ${value.toFixed(2)}`);
  }
  return low;
}"""


root = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=root))
Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p, TemporaryDirectory() as tmp:
    backend = os.environ.get("ENGINE", "chromium")
    browser = getattr(p, backend).launch(executable_path=shutil.which("google-chrome") if backend == "chromium" else None)
    for width in (320, 375, 1280):
        page = browser.new_page(viewport={"width": width, "height": 850}, accept_downloads=True)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(f"http://127.0.0.1:{server.server_port}/")
        assert page.evaluate("!!document.querySelector('link[rel~=icon]')"), "falta o ícone da página"
        assert page.evaluate("(document.querySelector('meta[name=description]')?.content || '').length >= 50"), "falta a descrição da página"
        # Navegação por comandos antes do carregamento de dados.
        page.locator("#command-open").click()
        expect(page.locator("#command-dialog")).to_be_visible()
        expect(page.locator("#command-search")).to_be_focused()
        page.locator("#command-search").fill("tema escuro")
        expect(page.locator("#command-results")).to_contain_text("Ativar tema escuro")
        page.get_by_role("button",name="Ativar tema escuro").click()
        expect(page.locator("html")).to_have_attribute("data-theme","dark")
        expect(page.locator("#command-dialog")).to_be_hidden()
        page.locator("#command-open").click()
        page.keyboard.press("Escape")
        expect(page.locator("#command-dialog")).to_be_hidden()
        page.keyboard.press("Control+k")
        expect(page.locator("#command-dialog")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("#command-dialog")).to_be_hidden()
        page.get_by_role("combobox", name="Tema da interface").select_option("system")
        expect(page.locator('.project-nav a[href="#insights"]')).to_be_hidden()
        theme = page.get_by_role("combobox", name="Tema da interface")
        for mode in ("dark", "light"):
            theme.select_option(mode)
            expect(page.locator("html")).to_have_attribute("data-theme", mode)
            assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") == mode
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.reload()
        expect(theme).to_have_value("light")
        theme.select_option("system")
        page.emulate_media(color_scheme="dark")
        expect(page.locator("html")).to_have_attribute("data-theme", "dark")
        page.emulate_media(color_scheme="light")
        expect(page.locator("html")).to_have_attribute("data-theme", "light")
        page.reload()
        page.keyboard.press("Tab")
        expect(page.locator(".skip")).to_be_focused()
        page.keyboard.press("Enter")
        assert page.evaluate("location.hash === document.querySelector('.skip').hash")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#receipt-flip").click()
        expect(page.locator(".receipt .net")).to_contain_text("R$ 2,00")
        page.locator("#receipt-flip").click()
        expect(page.locator(".receipt .net")).to_contain_text("R$ 69,80")
        page.locator("#demo").click()
        assert not errors, errors
        expect(page.locator("#metrics")).to_contain_text("R$ 1,50")
        expect(page.locator("#bank-panel")).to_be_visible()
        expect(page.locator('.project-nav a[href="#insights"]')).to_be_visible()
        expect(page.locator("#bank-panel")).to_contain_text("R$ 0,50")
        assert page.locator("#bank-results tr").count() >= 2
        expect(page.locator("#attention-title")).to_contain_text("divergência")
        expect(page.locator("#workflow-steps [aria-current=step]")).to_contain_text("Investigar")
        # Comandos usam grupos reais, preservando o cálculo.
        page.locator("#command-open").click()
        page.locator("#command-search").fill("0019")
        expect(page.locator('#command-results button[data-kind="group"]')).to_contain_text("Pedido 0019")
        page.locator('#command-results button[data-kind="group"]').click()
        expect(page.locator("#detail")).to_contain_text("Pedido 0019")
        trail = page.locator("#detail .money-trail")
        expect(trail).to_contain_text("R$ -1,50")
        expect(trail).to_contain_text("R$ -0,50")
        expect(trail).to_contain_text("Depósito menos previsto: R$ -2,00")
        expect(page.locator("#command-dialog")).to_be_hidden()
        page.locator('[data-quick-status="Divergente"]').click()
        expect(page.locator("#results tr")).to_have_count(1)
        expect(page.locator('[data-quick-status="Divergente"]')).to_have_attribute("aria-pressed","true")
        page.locator('[data-quick-status=""]').click()
        expect(page.locator('[data-quick-status=""]')).to_have_attribute("aria-pressed","true")
        expect(page.locator("#insights-cards")).to_contain_text("Grupos na seleção")
        expect(page.locator("#insights-status")).to_have_attribute("role", "img")
        # Rótulos de datas não devem se sobrepor nos layouts testados.
        labels = page.locator("#insights-events .insight-spark-date")
        boxes = [labels.nth(i).bounding_box() for i in range(labels.count())]
        assert all(x["x"] + x["width"] <= y["x"] + 1 for x,y in zip(boxes, boxes[1:])), (width, boxes)

        with page.expect_download() as insights_file:
            page.locator("#insights-export").click()
        assert "Situação" in Path(insights_file.value.path()).read_text(encoding="utf-8-sig")

        for mode in ("dark", "light"):
            theme.select_option(mode)
            page.evaluate("document.querySelectorAll('details').forEach(d => d.open = true)")
            page.evaluate("document.querySelector('.skip').focus()")
            page.wait_for_timeout(300)
            assert not page.evaluate(CONTRAST_SCAN), (mode, width, page.evaluate(CONTRAST_SCAN))
            page.locator("#command-open").click()
            assert not page.evaluate(CONTRAST_SCAN), ("comandos", mode, width, page.evaluate(CONTRAST_SCAN))
            page.keyboard.press("Escape")
            page.evaluate("document.activeElement.blur()")
        theme.select_option("system")
        if os.environ.get("CAPTURAR_DEMO") == "1":
            captures = root / "capturas"
            captures.mkdir(exist_ok=True)
            page.evaluate("scrollTo(0, 0)")
            page.screenshot(path=captures / f"demo-{width}.png", animations="disabled", full_page=True)
            page.locator("#command-open").click()
            page.screenshot(path=captures / f"comandos-{width}.png", animations="disabled")
            page.keyboard.press("Escape")

        expect(page.locator("#segments")).to_contain_text("Delivery")
        assert page.evaluate("getComputedStyle(document.querySelector('.segment th')).whiteSpace") == 'nowrap'
        page.locator("#segment-by").select_option("shop")
        expect(page.locator("#segments")).to_contain_text("Loja exemplo")
        with page.expect_download() as summary_file:
            page.locator("#segment-csv").click()
        summary_csv = Path(summary_file.value.path()).read_text(encoding="utf-8-sig")
        assert '"Loja"' in summary_csv and "Loja exemplo" in summary_csv
        page.locator("#status").select_option("Pendente")
        expect(page.locator("#segments tr td").nth(1)).to_have_text("—")
        expect(page.locator("#metrics strong").first).to_have_text("—")
        page.evaluate("window.print = () => {}")
        page.locator("#print").click()
        assert page.locator("#printout dd").nth(2).text_content() == "—"
        assert "Loja exemplo" in page.locator("#printout tbody").text_content()
        page.locator("#status").select_option("")
        page.evaluate("window.print = () => {}")
        page.locator("#print").click()
        assert "Sem comparação conclusiva" in page.locator("#printout").text_content()
        assert "1,50" in page.locator("#printout dl").text_content()
        page.locator("#direction").select_option("short")
        page.locator("#minimum").fill("1,50")
        expect(page.locator("#results tr")).to_have_count(1)
        page.locator("#minimum").fill("1,51")
        expect(page.locator("#results tr")).to_have_count(0)
        expect(page.locator("#count")).to_contain_text("Nenhum pedido")
        page.locator("#reset-filters").click()
        expect(page.locator("#query")).to_be_focused()
        page.locator("#order-results").select_option("difference")
        expect(page.locator("#results tr").first).to_contain_text("1,50")
        page.locator("#reset-filters").click()
        page.locator("#minimum").fill("")
        page.locator("#direction").select_option("")
        page.locator("#entry-type").select_option("comissao")
        expect(page.locator("#results")).to_contain_text("Lote L01")
        expect(page.locator("#results tr")).to_have_count(1)
        page.locator("#entry-type").select_option("")
        page.locator("#orders").set_input_files(root / "exemplos/pedidos-lote.csv")
        page.locator("#payments").set_input_files(root / "exemplos/repasses-lote.csv")
        page.get_by_text("Preparar prévia", exact=True).click()
        panel = page.locator("#maps article").first
        panel.get_by_text("Guardar mapeamento neste navegador",exact=True).click()
        panel.get_by_text("Aplicar mapeamento guardado",exact=True).click()
        expect(page.locator("#message")).to_contain_text("Mapeamento aplicado")
        expect(page.locator("#workflow-steps [aria-current=step]")).to_contain_text("Validar")
        page.locator("#confirm").click()
        expect(page.locator("#origin")).to_have_text("2 arquivo(s) nesta sessão")
        expect(page.locator("#workflow-steps [aria-current=step]")).to_contain_text("Investigar")
        expect(page.locator("#bank-panel")).to_be_hidden()
        expect(page.locator("#bank-filter-label")).to_be_hidden()
        page.get_by_text("Preparar prévia", exact=True).click()
        page.locator("#confirm").click()
        expect(page.locator("#message")).to_contain_text("já estão")
        page.locator("#cancel").click()
        page.locator("#status").select_option("Divergente")
        page.locator("#results").get_by_role("button", name="Pedido 0019", exact=True).click()
        page.get_by_label("Motivo da revisão").fill("Aguardando o extrato seguinte")
        page.get_by_text("Registrar revisão", exact=True).click()
        expect(page.locator("#results")).to_contain_text("revisado")
        page.locator("#status").select_option("Revisado")
        expect(page.locator("#count")).to_contain_text("1 grupo")
        with page.expect_download() as export:
            page.locator("#export").click()
        csv = Path(tmp, "evidencia.csv")
        export.value.save_as(csv)
        assert "Aguardando o extrato seguinte" in csv.read_text(encoding="utf-8")
        assert "L01" not in csv.read_text(encoding="utf-8")
        with page.expect_download() as backup:
            page.locator("#save").click()
        file = Path(tmp, "sessao.json")
        backup.value.save_as(file)
        page.reload()
        page.get_by_text("Restaurar um fechamento", exact=True).click()
        page.locator("#restore").set_input_files(file)
        expect(page.locator("#message")).to_have_text("Backup restaurado.")
        expect(page.locator("#results")).to_contain_text("revisado")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.locator("#orders").set_input_files({"name":"erro.csv","mimeType":"text/csv","buffer":b"pedido;valor\nx;invalido"})
        page.get_by_text("Preparar prévia", exact=True).click()
        page.locator("#confirm").click()
        expect(page.locator("#message")).to_contain_text("linha 2")
        expect(page.locator("#results")).to_contain_text("Lote L01")

        page.locator("#reset-filters").click()
        page.locator("#orders").set_input_files([])
        page.locator("#payments").set_input_files([])
        page.locator("#bank").set_input_files({"name":"depositos-lote.csv","mimeType":"text/csv",
            "buffer":b"pedido;lote;evento;valor\n;L01;b01;60,00\n;L01;b02;39,70\n0019;;b03;38,00"})
        page.get_by_text("Preparar prévia", exact=True).click()
        page.locator("#confirm").click()
        expect(page.locator("#bank-panel")).to_be_visible()
        expect(page.locator("#bank-filter-label")).to_be_visible()
        expect(page.locator("#bank-panel")).to_contain_text("R$ -0,50")
        # Mesmo com plataforma conferida, diferença bancária aparece como prioridade.
        page.locator("#status").select_option("Conferido")
        expect(page.locator("#attention-panel")).to_contain_text("depósito informado no banco")
        page.locator("#bank-status").select_option("Divergente")
        expect(page.locator("#results")).to_contain_text("Lote L01")
        page.locator("#reset-filters").click()
        with page.expect_download() as bank_backup:
            page.locator("#save").click()
        bank_file = Path(tmp, "com-banco.json")
        bank_backup.value.save_as(bank_file)
        page.reload()
        page.get_by_text("Restaurar um fechamento", exact=True).click()
        page.locator("#restore").set_input_files(bank_file)
        expect(page.locator("#bank-panel")).to_be_visible()
        expect(page.locator("#bank-panel")).to_contain_text("R$ -0,50")
        # Histórico adulterado falha sem substituir os arquivos já restaurados.
        altered = json.loads(bank_file.read_text(encoding="utf-8"))
        altered["notes"] = [{
            "at":"2026-11-22T00:00:00.000Z","key":"teste","signature":"teste","text":"x"*501
        }]
        invalid = Path(tmp, "backup-invalido.json")
        invalid.write_text(json.dumps(altered), encoding="utf-8")
        page.locator("#restore").set_input_files(invalid)
        expect(page.locator("#message")).to_contain_text("Histórico de revisão inválido")
        expect(page.locator("#bank-panel")).to_be_visible()
        assert not errors, errors
        # Movimento reduzido não depende de animação de entrada.
        page.emulate_media(reduced_motion="reduce")
        page.locator("#command-open").click()
        expect(page.locator("#command-dialog")).to_be_visible()
        assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        page.keyboard.press("Escape")
        page.close()
    browser.close()
server.shutdown()
server.server_close()
